#!/usr/bin/env python3
"""Wellfound MCP — uses Playwright + real Chrome, intercepts GraphQL from page load."""

import asyncio
import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
from urllib.parse import quote_plus

from Crypto.Cipher import AES
from Crypto.Hash import HMAC, SHA1
from Crypto.Protocol.KDF import PBKDF2
from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright

mcp = FastMCP("wellfound")

COOKIE_DB = os.path.expanduser(
    "~/Library/Application Support/Google/Chrome/Profile 1/Cookies"
)


def _load_cookies() -> list[dict]:
    r = subprocess.run(
        ["security", "find-generic-password", "-w", "-a", "Chrome", "-s", "Chrome Safe Storage"],
        capture_output=True, text=True,
    )
    pw = r.stdout.strip().encode()
    key = PBKDF2(pw, b"saltysalt", dkLen=16, count=1003,
                 prf=lambda p, s: HMAC.new(p, s, SHA1).digest())

    def _dec(blob: bytes) -> str:
        b = bytes(blob)
        if b[:3] == b"v10":
            raw = AES.new(key, AES.MODE_CBC, IV=b" " * 16).decrypt(b[3:])
            pad = raw[-1] if raw[-1] < 32 else 0
            raw = raw[:-pad] if pad else raw
            m = re.search(rb"[\x20-\x7e]{8,}", raw[16:])
            if m:
                return m.group(0).decode("ascii")
            m2 = re.search(rb"[\x20-\x7e]{4,}", raw)
            return m2.group(0).decode("ascii") if m2 else ""
        return b.decode("utf-8", errors="replace")

    tmp = tempfile.mktemp(suffix=".db")
    shutil.copy2(COOKIE_DB, tmp)
    try:
        conn = sqlite3.connect(tmp)
        rows = conn.execute(
            "SELECT name,encrypted_value,host_key,path,is_secure,is_httponly "
            "FROM cookies WHERE host_key LIKE '%wellfound%'"
        ).fetchall()
        conn.close()
    finally:
        os.unlink(tmp)

    out = []
    for name, enc, host, path, secure, httponly in rows:
        v = _dec(bytes(enc))
        if v:
            out.append({
                "name": name, "value": v, "domain": host.lstrip("."),
                "path": path, "secure": bool(secure),
                "httpOnly": bool(httponly), "sameSite": "Lax",
            })
    return out


async def _fetch_jobs(url: str, timeout: int = 25) -> dict:
    """Navigate to a Wellfound URL and intercept the JobSearchResultsX response."""
    cookies = _load_cookies()
    result_future: asyncio.Future = asyncio.get_event_loop().create_future()

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            channel="chrome",
            headless=True,
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/148.0.7778.168 Safari/537.36"
            )
        )
        await ctx.add_cookies(cookies)
        page = await ctx.new_page()

        async def on_response(response):
            if "graphql" not in response.url or result_future.done():
                return
            try:
                body = await response.body()
                data = json.loads(body)
                talent = (data.get("data") or {}).get("talent") or {}
                if "jobSearchResults" in talent:
                    result_future.set_result(talent["jobSearchResults"])
            except Exception:
                pass

        page.on("response", on_response)
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        except Exception:
            pass

        try:
            result = await asyncio.wait_for(result_future, timeout=timeout)
        except asyncio.TimeoutError:
            result = None
        finally:
            await browser.close()

    return result or {}


def _extract_jobs(search_results: dict) -> tuple[int, list[dict]]:
    """Pull job listings out of jobSearchResults structure."""
    total = search_results.get("totalJobListings") or search_results.get("totalCount") or 0
    jobs = []

    # Structure: startups.edges[].node = startup with highlightedJobListings
    edges = ((search_results.get("startups") or {}).get("edges") or [])
    for edge in edges:
        node = edge.get("node") or {}
        company = {
            "name": node.get("name") or node.get("slug", ""),
            "slug": node.get("slug", ""),
            "description": node.get("highConcept") or node.get("productDesc") or "",
            "size": node.get("companySize") or node.get("numEmployeesEnum") or "",
            "funding": node.get("fundingAmount") or "",
            "markets": [m.get("displayName", "") for m in (node.get("markets") or [])],
        }
        # Jobs can be in highlightedJobListings or jobListings
        listings = (
            node.get("highlightedJobListings")
            or node.get("jobListings")
            or []
        )
        for jl in listings:
            jobs.append({
                "title": jl.get("title") or jl.get("jobType") or "N/A",
                "slug": jl.get("slug") or "",
                "remote": jl.get("remote") or False,
                "locations": jl.get("locationNames") or [],
                "compensation": jl.get("compensation") or "",
                "jobType": jl.get("jobType") or "",
                "company": company,
            })

    # If no total from field, use count of edges
    if not total:
        total = search_results.get("totalJobListings") or len(jobs)

    return total, jobs


def _fmt(job: dict) -> str:
    c = job["company"]
    markets = ", ".join(c["markets"]) if c["markets"] else ""
    url = f"https://wellfound.com/jobs/{c['slug']}/{job['slug']}" if job["slug"] else ""
    lines = [
        f"**{job['title']}** at **{c['name']}**",
        f"URL: {url}",
        f"Remote: {job['remote']} | Locations: {', '.join(job['locations']) or 'N/A'} | Type: {job['jobType']}",
        f"Compensation: {job['compensation'] or 'N/A'}",
        f"Company: {c['description']} | Size: {c['size']} | Markets: {markets}",
    ]
    return "\n".join(l for l in lines if l.strip())


@mcp.tool()
async def search_jobs(
    query: str,
    remote: bool = False,
    page: int = 1,
) -> str:
    """Search Wellfound for jobs by title or keyword.

    Args:
        query: Job title or keyword, e.g. "product manager", "TPM", "software engineer"
        remote: True to filter remote-only jobs
        page: Page number (default 1)
    """
    url = f"https://wellfound.com/jobs?q={quote_plus(query)}&page={page}"
    if remote:
        url += "&remote=true"

    results = await _fetch_jobs(url)
    if not results:
        return "No results — Wellfound may be blocking or session expired. Open wellfound.com in Chrome and try again."

    total, jobs = _extract_jobs(results)
    if not jobs:
        # dump raw keys to help debug
        return f"Got response but no jobs parsed. Keys: {list(results.keys())}\nSample: {json.dumps(results)[:500]}"

    lines = [f"Found {total} jobs for '{query}' (page {page}):\n"]
    for i, j in enumerate(jobs[:10], 1):
        lines.append(f"--- {i} ---")
        lines.append(_fmt(j))
    return "\n".join(lines)


@mcp.tool()
async def check_auth() -> str:
    """Verify Chrome cookies are present and Wellfound is reachable."""
    try:
        cookies = _load_cookies()
        names = [c["name"] for c in cookies]
        has_session = "_wellfound" in names
        has_cf = "cf_clearance" in names
        if not has_session:
            return "Missing _wellfound cookie. Log into wellfound.com in Chrome."
        if not has_cf:
            return "Missing cf_clearance. Visit wellfound.com in Chrome to refresh."
        return f"Cookies OK ({len(cookies)} loaded: {', '.join(names)}). Run search_jobs to test."
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    mcp.run()

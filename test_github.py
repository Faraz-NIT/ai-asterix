"""Quick test for the GitHub issue creation feature."""

import asyncio
from dotenv import load_dotenv

load_dotenv()

from mcp_github import create_anomaly_issue

async def main():
    title = "Test: Monitoring Alert — 2026-03-01 12:00 UTC"
    body = (
        "## Anomaly Report\n\n"
        "_Opened via Aria voice assistant._\n\n"
        "### Detected Anomalies\n"
        "```\n"
        "API Error Rate (error_rate) has spiked to 12.4 vs avg 1.2 over last 6h\n"
        "```\n\n"
        "### Dashboard Snapshot\n"
        "```\n"
        "- API Error Rate: 12.4 (6h avg: 1.2)\n"
        "- CPU Usage: 87.3 (6h avg: 42.1)\n"
        "- Memory: 74.0 (6h avg: 71.2)\n"
        "```\n"
    )

    print("Creating GitHub issue...")
    result = await create_anomaly_issue(title, body)
    print(result)

asyncio.run(main())

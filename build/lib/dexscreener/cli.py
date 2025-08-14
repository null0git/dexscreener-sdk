from __future__ import annotations
import asyncio, json
from typing import List
import click
from rich.console import Console
from rich.table import Table
from .client_sync import DexScreenerAPI
from .client_async import AsyncDexScreenerAPI

console = Console()

def _print_pairs_table(pairs: List[dict]) -> None:
    table = Table(show_lines=False, title="DexScreener Pairs")
    for col in ["Chain", "Base", "Quote", "Price USD", "24h Volume", "Liquidity USD", "URL"]:
        table.add_column(col)
    for p in pairs:
        base = p.get("baseToken", {}).get("symbol", "?")
        quote = p.get("quoteToken", {}).get("symbol", "?")
        table.add_row(
            p.get("chainId", "?"),
            base, quote,
            str(p.get("priceUsd", "?")),
            str(p.get("volume", {}).get("h24", "?")),
            str(p.get("liquidity", {}).get("usd", "?")),
            p.get("url", "") or "",
        )
    console.print(table)

@click.group()
def main() -> None:
    """DexScreener CLI"""

@main.command("search")
@click.argument("query")
@click.option("--format", "fmt", type=click.Choice(["table", "json", "raw"]), default="table")
@click.option("--async", "use_async", is_flag=True, help="Use async client")
def search_cmd(query: str, use_async: bool, fmt: str) -> None:
    if use_async:
        async def run() -> None:
            api = AsyncDexScreenerAPI()
            data = await api.search_pairs(query, raw=True)
            if fmt == "json": console.print_json(data=data)
            elif fmt == "raw": print(json.dumps(data, indent=2))
            else: _print_pairs_table(data.get("pairs", []))
        asyncio.run(run())
    else:
        api = DexScreenerAPI()
        data = api.search_pairs(query, raw=True)
        if fmt == "json": console.print_json(data=data)
        elif fmt == "raw": print(json.dumps(data, indent=2))
        else: _print_pairs_table(data.get("pairs", []))

@main.command("get-pair")
@click.argument("chain_id")
@click.argument("pair_id")
@click.option("--format", "fmt", type=click.Choice(["table", "json", "raw"]), default="json")
@click.option("--async", "use_async", is_flag=True, help="Use async client")
def get_pair_cmd(chain_id: str, pair_id: str, use_async: bool, fmt: str) -> None:
    if use_async:
        async def run() -> None:
            api = AsyncDexScreenerAPI()
            data = await api.get_pair(chain_id, pair_id, raw=True)
            if fmt == "json": console.print_json(data=data)
            elif fmt == "raw": print(json.dumps(data, indent=2))
            else: _print_pairs_table(data.get("pairs", []))
        asyncio.run(run())
    else:
        api = DexScreenerAPI()
        data = api.get_pair(chain_id, pair_id, raw=True)
        if fmt == "json": console.print_json(data=data)
        elif fmt == "raw": print(json.dumps(data, indent=2))
        else: _print_pairs_table(data.get("pairs", []))

@main.command("tokens")
@click.argument("token_addresses")
@click.option("--format", "fmt", type=click.Choice(["table", "json", "raw"]), default="table")
@click.option("--async", "use_async", is_flag=True, help="Use async client")
def tokens_cmd(token_addresses: str, use_async: bool, fmt: str) -> None:
    if use_async:
        async def run() -> None:
            api = AsyncDexScreenerAPI()
            data = await api.get_pairs_by_token(token_addresses, raw=True)
            if fmt == "json": console.print_json(data=data)
            elif fmt == "raw": print(json.dumps(data, indent=2))
            else: _print_pairs_table(data.get("pairs", []))
        asyncio.run(run())
    else:
        api = DexScreenerAPI()
        data = api.get_pairs_by_token(token_addresses, raw=True)
        if fmt == "json": console.print_json(data=data)
        elif fmt == "raw": print(json.dumps(data, indent=2))
        else: _print_pairs_table(data.get("pairs", []))

#!/usr/bin/env python3
"""
UK Matched Betting Calculator

Scans UK bookmakers and Betfair Exchange to find the best
qualifying and free bet opportunities for matched betting.

Requires UKOddsApi Starter plan (includes Betfair Exchange).
Sign up at https://ukoddsapi.com

Usage:
    pip install -r requirements.txt
    cp .env.example .env
    python calculator.py
"""

import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("UKODDS_API_KEY")
BASE_URL = os.getenv("UKODDS_BASE_URL", "https://api.ukoddsapi.com")
BETFAIR_CODE = "UO006"
QUALIFYING_STAKE = float(os.getenv("QUALIFYING_STAKE", "10"))
FREE_BET_AMOUNT = float(os.getenv("FREE_BET_AMOUNT", "25"))
COMMISSION = float(os.getenv("BETFAIR_COMMISSION", "0.05"))
MIN_RATING = float(os.getenv("MIN_RATING", "92"))
LEAGUES = os.getenv("LEAGUES", "premier-league,championship").split(",")

if not API_KEY:
    print("❌ UKODDS_API_KEY not set. Copy .env.example to .env and add your key.")
    sys.exit(1)

headers = {"X-Api-Key": API_KEY}


def matched_bet(back_odds, lay_odds, stake, commission=0.05, is_free=False):
    """Calculate matched betting stakes and outcomes."""
    if is_free:
        lay_stake = (back_odds - 1) * stake / (lay_odds - commission)
        liability = lay_stake * (lay_odds - 1)
        profit = min(
            (back_odds - 1) * stake - liability,
            lay_stake * (1 - commission),
        )
        return {
            "lay_stake": round(lay_stake, 2),
            "liability": round(liability, 2),
            "profit": round(profit, 2),
            "pct": round(profit / stake * 100, 1),
        }
    else:
        lay_stake = back_odds * stake / (lay_odds - commission)
        liability = lay_stake * (lay_odds - 1)
        loss = max(
            -(((back_odds - 1) * stake) - liability),
            -(lay_stake * (1 - commission) - stake),
        )
        return {
            "lay_stake": round(lay_stake, 2),
            "liability": round(liability, 2),
            "loss": round(loss, 2),
            "pct": round(loss / stake * 100, 1),
        }


def scan_opportunities():
    """Scan all leagues for matched betting opportunities."""
    all_opps = []

    for league in LEAGUES:
        league = league.strip()
        try:
            events = requests.get(
                f"{BASE_URL}/v1/football/events",
                headers=headers,
                params={"league": league},
                timeout=15,
            ).json().get("events", [])
        except Exception as e:
            print(f"   ❌ Error fetching {league}: {e}")
            continue

        print(f"   Scanning {league}: {len(events)} fixtures")

        for event in events:
            try:
                odds = requests.get(
                    f"{BASE_URL}/v1/football/events/{event['event_id']}/odds",
                    headers=headers,
                    params={"package": "core", "odds_format": "decimal"},
                    timeout=15,
                ).json()
            except Exception:
                continue

            for market in odds.get("markets", []):
                if market["market_name"] != "Win Market":
                    continue

                sels = {}
                for sel in market["selections"]:
                    sn = sel["selection_name"]
                    if sn not in sels:
                        sels[sn] = {"back": [], "lay": None}
                    if sel["bookmaker_code"] == BETFAIR_CODE:
                        sels[sn]["lay"] = sel["odds"]
                    else:
                        sels[sn]["back"].append({
                            "bookmaker": sel["bookmaker_name"],
                            "odds": sel["odds"],
                        })

                for sn, data in sels.items():
                    if not data["lay"] or not data["back"]:
                        continue
                    for bm in data["back"]:
                        rating = (bm["odds"] / data["lay"]) * 100
                        if rating >= MIN_RATING:
                            qual = matched_bet(bm["odds"], data["lay"], QUALIFYING_STAKE, COMMISSION, False)
                            free = matched_bet(bm["odds"], data["lay"], FREE_BET_AMOUNT, COMMISSION, True)
                            all_opps.append({
                                "match": event["event_title"],
                                "selection": sn,
                                "bookmaker": bm["bookmaker"],
                                "back": bm["odds"],
                                "lay": data["lay"],
                                "rating": round(rating, 1),
                                "qual_loss": qual["loss"],
                                "qual_lay": qual["lay_stake"],
                                "free_profit": free["profit"],
                                "free_lay": free["lay_stake"],
                                "free_pct": free["pct"],
                            })

    return sorted(all_opps, key=lambda x: -x["rating"])


def main():
    r = requests.get(f"{BASE_URL}/v1/auth/verify", headers=headers, timeout=10)
    if not r.json().get("ok"):
        print("❌ Invalid API key. Get yours at ukoddsapi.com")
        sys.exit(1)

    print("=" * 85)
    print("🇬🇧  UK MATCHED BETTING CALCULATOR")
    print(f"    Qualifying stake: £{QUALIFYING_STAKE} | Free bet: £{FREE_BET_AMOUNT}")
    print(f"    Min rating: {MIN_RATING}% | Commission: {COMMISSION*100:.0f}%")
    print(f"    Leagues: {', '.join(LEAGUES)}")
    print("=" * 85)

    print("\n🔍 Scanning fixtures...\n")
    opps = scan_opportunities()

    if not opps:
        print("No opportunities found at current settings. Try lowering MIN_RATING.")
        return

    # Qualifying bets
    print(f"\n📋 BEST QUALIFYING BETS ({len(opps)} found, rating ≥ {MIN_RATING}%)\n")
    print(f"{'Match':<30}{'Sel.':<12}{'Bookie':<15}{'Back':>6}{'Lay':>6}{'Rate':>7}{'Loss':>8}{'Lay£':>8}")
    print(f"{'-'*92}")

    for opp in opps[:20]:
        print(
            f"{opp['match'][:29]:<30}"
            f"{opp['selection'][:11]:<12}"
            f"{opp['bookmaker'][:14]:<15}"
            f"{opp['back']:>6.2f}"
            f"{opp['lay']:>6.2f}"
            f"{opp['rating']:>6.1f}%"
            f"{'£'+f'{opp[\"qual_loss\"]:.2f}':>8}"
            f"{'£'+f'{opp[\"qual_lay\"]:.2f}':>8}"
        )

    # Free bet opportunities
    free_sorted = sorted(opps, key=lambda x: -x["free_profit"])
    print(f"\n🎁 BEST FREE BET OPPORTUNITIES (£{FREE_BET_AMOUNT} free bet)\n")
    print(f"{'Match':<30}{'Sel.':<12}{'Bookie':<15}{'Back':>6}{'Lay':>6}{'Profit':>8}{'%':>6}{'Lay£':>8}")
    print(f"{'-'*91}")

    for opp in free_sorted[:20]:
        print(
            f"{opp['match'][:29]:<30}"
            f"{opp['selection'][:11]:<12}"
            f"{opp['bookmaker'][:14]:<15}"
            f"{opp['back']:>6.2f}"
            f"{opp['lay']:>6.2f}"
            f"{'£'+f'{opp[\"free_profit\"]:.2f}':>8}"
            f"{opp['free_pct']:>5.0f}%"
            f"{'£'+f'{opp[\"free_lay\"]:.2f}':>8}"
        )


if __name__ == "__main__":
    main()

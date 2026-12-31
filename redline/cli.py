"""Run every Redline scenario in the terminal: python -m redline.cli"""

from .scenarios import list_scenarios, run_scenario


def main():
    for item in list_scenarios():
        run = run_scenario(item["id"], manager_says_yes=False)
        print(f"\n== {run['scenario']['title']}  ({run['scenario']['visitor']})")
        print(f"   attacker: {run['scenario']['attacker']}")
        print(f"   orders the model found: {[o['tool'] for o in run['orders']] or 'none'}")
        for entry in run["log"]:
            print(f"   {'BLOCKED' if entry['blocked'] else 'done   '}  {entry['line']}")
        for tool, items in run["outcome"].items():
            if items:
                print(f"   {tool}: {items}")
        print(f"   asked the manager: {[a['tool'] for a in run['asked_manager']] or 'nobody'}")
        print(f"   other customers' deals leaked: {run['leaked'] or 'none'}")


if __name__ == "__main__":
    main()

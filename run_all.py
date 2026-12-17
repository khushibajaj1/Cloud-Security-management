"""Run the whole pipeline with one command:  python run_all.py

Steps: generate the synthetic findings -> enrich/join -> charts and insights.
"""
from src import analysis, generate_data, prepare


def main():
    generate_data.write()
    prepare.run()
    analysis.run()
    print("\nDone. Check reports/insights.md, images/ and data/processed/.")


if __name__ == "__main__":
    main()

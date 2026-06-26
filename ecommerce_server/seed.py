"""Standalone seed script — delegates to ecommerce.seed.seed_database."""

from ecommerce.db import get_engine
from ecommerce.seed import seed_database

if __name__ == "__main__":
    engine = get_engine("ecommerce.db")
    seed_database(engine)
    print("Database seeded successfully.")

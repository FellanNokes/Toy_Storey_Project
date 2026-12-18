from export import export_years
from products import get_products
from storage import save_csv

START_YEAR = 2022
END_YEAR = 2026

if __name__ == "__main__":
    products = get_products()

    save_csv(products, "products.csv")
    export_years(products, START_YEAR, END_YEAR)

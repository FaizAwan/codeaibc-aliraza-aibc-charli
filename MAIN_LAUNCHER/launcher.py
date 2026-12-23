"""Central launcher — shows all 9 business categories (78 apps) and starts the chosen app."""
import os, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CATEGORIES = {
    "01_FOOD_AND_AGRICULTURE": ["Grocery Store", "Fruit Vendor", "Dairy Shop", "Bakery", "Seed & Fertilizer Store", "Poultry Farm", "Food Catering", "Restaurant POS", "Tea Stall"],
    "02_RETAIL_AND_TRADE": ["General Store", "Clothing Shop", "Mobile Accessories", "Cosmetics Store", "Stationery Shop", "Gift Shop", "Footwear Store", "Jewellery Shop", "Wholesale Trader"],
    "03_SERVICES": ["Tailor Shop", "Barber Salon", "Laundry", "Car Workshop", "Electrician", "Plumber Services", "Photography Studio", "Event Management", "Printing Press"],
    "04_HEALTH_AND_PHARMA": ["Medical Store", "Clinic", "Laboratory", "Dental Clinic", "Optical Store", "Physiotherapy", "Homeopathic Store", "Veterinary Clinic", "Medical Equipment"],
    "05_EDUCATION": ["School", "Academy", "Tuition Center", "Computer Institute", "Quran Center", "Library", "Book Store", "Daycare", "Vocational Training"],
    "06_TRANSPORT": ["Taxi Service", "Rent-a-Car", "Goods Transport", "Bus Service", "Bike Courier", "Fuel Station", "Tires Shop", "Auto Parts", "Driving School"],
    "07_CONSTRUCTION": ["Hardware Store", "Cement Dealer", "Steel Supplier", "Paint Store", "Sanitary Fittings", "Marble & Tiles", "Electrical Supplies", "Timber Store", "Contractor Office"],
    "08_MANUFACTURING": ["Garments Unit", "Furniture Factory", "Plastic Molding", "Packaging Unit", "Food Processing", "Chemical Supply", "Machine Workshop", "Textile Loom", "Brick Kiln"],
    "09_OTHER_BUSINESSES": ["Property Dealer", "Travel Agency", "Gym", "Sports Goods", "Pet Shop", "Mobile Repair", "Internet Cafe", "Security Services", "Cleaning Services"],
}

def app_dir(category: str) -> str:
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "apps", category)

def launch(category: str, app_name: str):
    """Each app folder exposes main.run(); the shared engine does the rest."""
    sys.path.insert(0, app_dir(category))
    mod = importlib.import_module("main")
    mod.run(app_name)

def run():
    from PySide6.QtWidgets import QApplication, QDialog, QListWidget, QVBoxLayout, QLabel, QPushButton
    qt = QApplication(sys.argv)
    dlg = QDialog()
    dlg.setWindowTitle("Enterprise Suite — Central Launcher (78 apps)")
    dlg.resize(520, 640)
    lay = QVBoxLayout(dlg)
    lay.addWidget(QLabel("Choose a business category, then an application:"))
    cats = QListWidget()
    cats.addItems(CATEGORIES.keys())
    lay.addWidget(cats, 2)
    apps = QListWidget()
    lay.addWidget(apps, 3)
    go = QPushButton("Launch application")
    lay.addWidget(go)

    def fill_apps():
        apps.clear()
        apps.addItems(CATEGORIES[cats.currentItem().text()] if cats.currentItem() else [])
    cats.currentRowChanged.connect(fill_apps)
    cats.setCurrentRow(0)

    def start():
        cat = cats.currentItem().text()
        app = apps.currentItem().text() if apps.currentItem() else None
        if not app:
            return
        dlg.close()
        launch(cat, app)
    go.clicked.connect(start)
    dlg.exec()

if __name__ == "__main__":
    run()
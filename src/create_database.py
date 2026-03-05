"""
Create New Database with 50 Sample Products
Creates outfit.db with products, images, and buy links
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("outfit.db")

# 50 products across 5 categories
PRODUCTS = [
    # TOP - 10 items
    {"category": "TOP", "name": "Cotton Crew Neck T-Shirt", "brand": "Everlane", "price": 18.00, "color": "white", "material": "cotton", "style_tags": "casual basic minimalist", "season": "all-season"},
    {"category": "TOP", "name": "Linen Button-Down Shirt", "brand": "J.Crew", "price": 79.50, "color": "blue", "material": "linen", "style_tags": "casual smart dressy", "season": "summer"},
    {"category": "TOP", "name": "Merino Wool Sweater", "brand": "Uniqlo", "price": 49.90, "color": "navy", "material": "wool", "style_tags": "casual warm cozy", "season": "winter"},
    {"category": "TOP", "name": "Thermal Long Sleeve Shirt", "brand": "Uniqlo", "price": 29.90, "color": "gray", "material": "cotton-polyester", "style_tags": "casual warm layering", "season": "fall winter"},
    {"category": "TOP", "name": "Oxford Button-Down", "brand": "J.Crew", "price": 69.50, "color": "white", "material": "cotton", "style_tags": "smart-casual business preppy", "season": "all-season"},
    {"category": "TOP", "name": "Henley Long Sleeve", "brand": "Gap", "price": 34.95, "color": "navy", "material": "cotton", "style_tags": "casual relaxed", "season": "fall"},
    {"category": "TOP", "name": "V-Neck Sweater", "brand": "Everlane", "price": 75.00, "color": "charcoal", "material": "cashmere", "style_tags": "smart-casual elegant", "season": "winter"},
    {"category": "TOP", "name": "Flannel Shirt", "brand": "Uniqlo", "price": 39.90, "color": "red", "material": "cotton", "style_tags": "casual rugged outdoor", "season": "fall winter"},
    {"category": "TOP", "name": "Polo Shirt", "brand": "Everlane", "price": 35.00, "color": "navy", "material": "pique-cotton", "style_tags": "smart-casual sporty", "season": "spring summer"},
    {"category": "TOP", "name": "Turtleneck Sweater", "brand": "COS", "price": 79.00, "color": "black", "material": "merino-wool", "style_tags": "minimalist elegant warm", "season": "winter"},
    
    # BOTTOM - 10 items
    {"category": "BOTTOM", "name": "Slim Fit Chinos", "brand": "J.Crew", "price": 79.50, "color": "khaki", "material": "cotton", "style_tags": "smart-casual business versatile", "season": "all-season"},
    {"category": "BOTTOM", "name": "Dark Wash Jeans", "brand": "Everlane", "price": 68.00, "color": "indigo", "material": "denim", "style_tags": "casual classic everyday", "season": "all-season"},
    {"category": "BOTTOM", "name": "Corduroy Pants", "brand": "Gap", "price": 69.95, "color": "brown", "material": "corduroy", "style_tags": "casual retro textured", "season": "fall winter"},
    {"category": "BOTTOM", "name": "Wool Dress Pants", "brand": "Banana Republic", "price": 98.00, "color": "charcoal", "material": "wool", "style_tags": "formal business professional", "season": "fall winter"},
    {"category": "BOTTOM", "name": "Jogger Pants", "brand": "Uniqlo", "price": 39.90, "color": "black", "material": "cotton-blend", "style_tags": "casual athletic comfortable", "season": "all-season"},
    {"category": "BOTTOM", "name": "Cargo Pants", "brand": "Gap", "price": 59.95, "color": "olive", "material": "cotton", "style_tags": "casual utility outdoor", "season": "all-season"},
    {"category": "BOTTOM", "name": "Linen Pants", "brand": "Everlane", "price": 78.00, "color": "beige", "material": "linen", "style_tags": "casual relaxed breathable", "season": "summer"},
    {"category": "BOTTOM", "name": "Fleece Sweatpants", "brand": "Uniqlo", "price": 29.90, "color": "gray", "material": "fleece", "style_tags": "casual loungewear comfortable", "season": "fall winter"},
    {"category": "BOTTOM", "name": "Athletic Shorts", "brand": "Uniqlo", "price": 19.90, "color": "navy", "material": "polyester", "style_tags": "athletic sporty active", "season": "spring summer"},
    {"category": "BOTTOM", "name": "Straight Leg Jeans", "brand": "Everlane", "price": 68.00, "color": "black", "material": "denim", "style_tags": "casual classic versatile", "season": "all-season"},
    
    # OUTER - 10 items
    {"category": "OUTERWEAR", "name": "Puffer Jacket", "brand": "Uniqlo", "price": 79.90, "color": "black", "material": "nylon-down", "style_tags": "casual warm winter functional", "season": "winter"},
    {"category": "OUTERWEAR", "name": "Wool Peacoat", "brand": "J.Crew", "price": 298.00, "color": "navy", "material": "wool", "style_tags": "classic elegant dressy", "season": "winter"},
    {"category": "OUTERWEAR", "name": "Denim Jacket", "brand": "Everlane", "price": 98.00, "color": "blue", "material": "denim", "style_tags": "casual classic versatile", "season": "spring fall"},
    {"category": "OUTERWEAR", "name": "Bomber Jacket", "brand": "Gap", "price": 89.95, "color": "olive", "material": "nylon", "style_tags": "casual sporty urban", "season": "fall spring"},
    {"category": "OUTERWEAR", "name": "Trench Coat", "brand": "Banana Republic", "price": 198.00, "color": "tan", "material": "cotton", "style_tags": "classic elegant business", "season": "spring fall"},
    {"category": "OUTERWEAR", "name": "Fleece Jacket", "brand": "Uniqlo", "price": 39.90, "color": "gray", "material": "fleece", "style_tags": "casual outdoor warm", "season": "fall winter"},
    {"category": "OUTERWEAR", "name": "Leather Jacket", "brand": "Everlane", "price": 398.00, "color": "black", "material": "leather", "style_tags": "edgy classic stylish", "season": "fall spring"},
    {"category": "OUTERWEAR", "name": "Rain Jacket", "brand": "Uniqlo", "price": 59.90, "color": "navy", "material": "polyester", "style_tags": "functional outdoor practical", "season": "spring fall"},
    {"category": "OUTERWEAR", "name": "Quilted Vest", "brand": "Gap", "price": 69.95, "color": "navy", "material": "nylon", "style_tags": "casual layering preppy", "season": "fall"},
    {"category": "OUTERWEAR", "name": "Cardigan Sweater", "brand": "Everlane", "price": 88.00, "color": "charcoal", "material": "wool", "style_tags": "casual cozy comfortable", "season": "fall winter"},
    
    # SHOES - 10 items
    {"category": "SHOES", "name": "White Sneakers", "brand": "Everlane", "price": 98.00, "color": "white", "material": "leather", "style_tags": "casual minimalist versatile", "season": "all-season"},
    {"category": "SHOES", "name": "Chelsea Boots", "brand": "Thursday Boot", "price": 199.00, "color": "brown", "material": "leather", "style_tags": "dressy classic elegant", "season": "fall winter"},
    {"category": "SHOES", "name": "Running Shoes", "brand": "Nike", "price": 120.00, "color": "black", "material": "mesh-synthetic", "style_tags": "athletic sporty functional", "season": "all-season"},
    {"category": "SHOES", "name": "Loafers", "brand": "Everlane", "price": 168.00, "color": "brown", "material": "leather", "style_tags": "smart-casual dressy preppy", "season": "spring summer fall"},
    {"category": "SHOES", "name": "Desert Boots", "brand": "Clarks", "price": 130.00, "color": "tan", "material": "suede", "style_tags": "casual classic comfortable", "season": "fall spring"},
    {"category": "SHOES", "name": "Canvas Sneakers", "brand": "Vans", "price": 65.00, "color": "navy", "material": "canvas", "style_tags": "casual classic versatile", "season": "spring summer"},
    {"category": "SHOES", "name": "Dress Shoes", "brand": "Everlane", "price": 198.00, "color": "black", "material": "leather", "style_tags": "formal business professional", "season": "all-season"},
    {"category": "SHOES", "name": "Hiking Boots", "brand": "Timberland", "price": 189.00, "color": "brown", "material": "leather", "style_tags": "outdoor rugged functional", "season": "fall winter"},
    {"category": "SHOES", "name": "Slip-On Sneakers", "brand": "Vans", "price": 55.00, "color": "black", "material": "canvas", "style_tags": "casual comfortable easy", "season": "spring summer fall"},
    {"category": "SHOES", "name": "Winter Boots", "brand": "Sorel", "price": 169.00, "color": "black", "material": "leather-rubber", "style_tags": "warm functional outdoor", "season": "winter"},
    
    # ACCESSORIES - 10 items
    {"category": "ACCESSORY", "name": "Leather Belt", "brand": "Everlane", "price": 58.00, "color": "brown", "material": "leather", "style_tags": "classic versatile essential", "season": "all-season"},
    {"category": "ACCESSORY", "name": "Canvas Backpack", "brand": "Everlane", "price": 98.00, "color": "navy", "material": "canvas", "style_tags": "casual functional everyday", "season": "all-season"},
    {"category": "ACCESSORY", "name": "Wool Beanie", "brand": "Uniqlo", "price": 14.90, "color": "gray", "material": "wool", "style_tags": "casual warm cozy", "season": "fall winter"},
    {"category": "ACCESSORY", "name": "Leather Wallet", "brand": "Bellroy", "price": 89.00, "color": "black", "material": "leather", "style_tags": "minimalist functional elegant", "season": "all-season"},
    {"category": "ACCESSORY", "name": "Sunglasses", "brand": "Warby Parker", "price": 95.00, "color": "black", "material": "acetate", "style_tags": "classic stylish functional", "season": "spring summer"},
    {"category": "ACCESSORY", "name": "Cashmere Scarf", "brand": "Everlane", "price": 75.00, "color": "charcoal", "material": "cashmere", "style_tags": "elegant warm luxurious", "season": "fall winter"},
    {"category": "ACCESSORY", "name": "Canvas Tote Bag", "brand": "Everlane", "price": 45.00, "color": "natural", "material": "canvas", "style_tags": "casual versatile everyday", "season": "all-season"},
    {"category": "ACCESSORY", "name": "Leather Gloves", "brand": "Banana Republic", "price": 78.00, "color": "black", "material": "leather", "style_tags": "elegant warm dressy", "season": "winter"},
    {"category": "ACCESSORY", "name": "Baseball Cap", "brand": "New Era", "price": 29.99, "color": "navy", "material": "cotton", "style_tags": "casual sporty everyday", "season": "spring summer"},
    {"category": "ACCESSORY", "name": "Watch", "brand": "Timex", "price": 89.00, "color": "silver", "material": "stainless-steel", "style_tags": "classic versatile everyday", "season": "all-season"},
]

def get_image_url(category, item_id):
    # 简单的真实图片映射（演示用）
    # 包含所有可能的类别名称（单数/复数/大小写）
    base_images = {
        'TOP': 'https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=600',
        'BOTTOM': 'https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=600',
        'OUTERWEAR': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600',
        'SHOES': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=600',
        'ACCESSORY': 'https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=600'
    }
    return base_images.get(category, base_images['TOP'])

def get_buy_link(brand, name, item_id):
    # 使用品牌官网主页（真实可访问）
    brand_urls = {
        'Everlane': 'https://www.everlane.com',
        'J.Crew': 'https://www.jcrew.com',
        'Uniqlo': 'https://www.uniqlo.com/us/en',
        'Gap': 'https://www.gap.com',
        'Banana Republic': 'https://bananarepublic.gap.com',
        'COS': 'https://www.cosstores.com',
        'Thursday Boot': 'https://thursdayboots.com',
        'Nike': 'https://www.nike.com',
        'Clarks': 'https://www.clarksusa.com',
        'Vans': 'https://www.vans.com',
        'Timberland': 'https://www.timberland.com',
        'Sorel': 'https://www.sorel.com',
        'Bellroy': 'https://bellroy.com',
        'Warby Parker': 'https://www.warbyparker.com',
        'New Era': 'https://www.neweracap.com',
        'Timex': 'https://www.timex.com',
        'Madewell': 'https://www.madewell.com',
        'H&M': 'https://www2.hm.com'
    }
    
    return brand_urls.get(brand, f"https://www.google.com/search?q={brand}+{name.replace(' ', '+')}&tbm=shop")

def create_database():
    print("=" * 70)
    print("🎨 Creating New Product Database")
    print("=" * 70)
    
    if DB_PATH.exists():
        DB_PATH.unlink()
    
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    
    cur.execute("""
        CREATE TABLE items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            price REAL NOT NULL,
            color TEXT,
            material TEXT,
            style_tags TEXT,
            season TEXT,
            image_url TEXT,
            buy_link TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    for idx, product in enumerate(PRODUCTS, 1):
        image_url = get_image_url(product['category'], idx)
        buy_link = get_buy_link(product['brand'], product['name'], idx)
        
        cur.execute("""
            INSERT INTO items (category, name, brand, price, color, material, 
                             style_tags, season, image_url, buy_link)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            product['category'], product['name'], product['brand'], product['price'],
            product['color'], product['material'], product['style_tags'], product['season'],
            image_url, buy_link
        ))
    
    con.commit()
    
    print(f"\n✅ Created outfit.db with {len(PRODUCTS)} products!")
    print("\n📝 Next: uvicorn app.main:app --reload --port 8000")
    
    con.close()

if __name__ == "__main__":
    create_database()
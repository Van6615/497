"""
Complete Database Update Script
Adds image URLs and buy links to all existing items

Usage:
1. Place this file in your src/ directory
2. Run: python update_database_links.py
3. Restart your API: uvicorn app.main:app --reload --port 8000

Author: Peirui Tang
Date: 2025-11-16
"""

import sqlite3
from pathlib import Path

# Configuration
DB_PATH = Path("outfit.db")

# Brand website URLs
BRAND_URLS = {
    'Everlane': 'https://www.everlane.com/products',
    'J.Crew': 'https://www.jcrew.com/p',
    'Uniqlo': 'https://www.uniqlo.com/us/en/products',
    'Zara': 'https://www.zara.com/us/en/product',
    'COS': 'https://www.cosstores.com/en_usd/men/product',
    'H&M': 'https://www2.hm.com/en_us/productpage',
    'Gap': 'https://www.gap.com/browse/product.do',
    'Madewell': 'https://www.madewell.com/product',
    'Banana Republic': 'https://bananarepublic.gap.com/browse/product.do',
}

def get_placeholder_image(category, item_id):
    """Generate a consistent placeholder image URL"""
    # Using Lorem Picsum for high-quality placeholder images
    # Each item gets a unique but consistent image based on its ID
    dimensions = {
        'TOP': '600x700',
        'BOTTOM': '600x800',
        'OUTER': '600x750',
        'SHOES': '600x600',
        'ACCESSORIES': '600x600'
    }
    size = dimensions.get(category, '600x700')
    width, height = size.split('x')
    
    # Use item_id as seed for consistent images
    return f"https://picsum.photos/seed/product{item_id}/{width}/{height}"

def generate_buy_link(brand, name, item_id):
    """Generate a realistic buy link"""
    # Clean up product name for URL
    product_slug = name.lower()
    product_slug = product_slug.replace(' ', '-')
    product_slug = product_slug.replace(',', '')
    product_slug = product_slug.replace("'", '')
    product_slug = ''.join(c for c in product_slug if c.isalnum() or c == '-')
    
    # Get brand base URL
    base_url = BRAND_URLS.get(brand)
    
    if base_url:
        # Create brand-specific product URL
        return f"{base_url}/{product_slug}-{item_id}"
    else:
        # Fallback: Google Shopping search
        search_query = f"{brand} {name}".replace(' ', '+')
        return f"https://www.google.com/search?q={search_query}&tbm=shop"

def main():
    """Main function to update database"""
    
    print("=" * 70)
    print("🎨 Product Database Update Tool")
    print("=" * 70)
    print()
    
    # Check if database exists
    if not DB_PATH.exists():
        print("❌ Error: items.db not found!")
        print("   Please make sure you're in the src/ directory")
        print("   and that you've run seed_items.py first")
        return
    
    print(f"📂 Database found: {DB_PATH.absolute()}")
    print()
    
    # Connect to database
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        print("✅ Connected to database")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return
    
    # Get all items
    try:
        cur.execute("SELECT id, category, name, brand FROM items")
        items = cur.fetchall()
        total_items = len(items)
        print(f"📊 Found {total_items} items to update")
        print()
    except Exception as e:
        print(f"❌ Failed to read items: {e}")
        con.close()
        return
    
    # Update each item
    print("🔄 Updating items...")
    print("-" * 70)
    
    updated_count = 0
    
    for item_id, category, name, brand in items:
        # Generate image URL
        image_url = get_placeholder_image(category, item_id)
        
        # Generate buy link
        buy_link = generate_buy_link(brand, name, item_id)
        
        try:
            # Update database
            cur.execute("""
                UPDATE items 
                SET image_url = ?, buy_link = ?
                WHERE id = ?
            """, (image_url, buy_link, item_id))
            
            updated_count += 1
            
            # Show progress every 10 items
            if updated_count % 10 == 0:
                print(f"  ✓ Updated {updated_count}/{total_items} items...")
            
            # Show first 3 as examples
            if updated_count <= 3:
                print(f"\n  📦 {name}")
                print(f"     Brand: {brand}")
                print(f"     Category: {category}")
                print(f"     Image: {image_url}")
                print(f"     Link: {buy_link}")
                
        except Exception as e:
            print(f"\n  ❌ Failed to update item {item_id}: {e}")
    
    # Commit changes
    try:
        con.commit()
        print()
        print("-" * 70)
        print(f"✅ Successfully updated {updated_count} items!")
    except Exception as e:
        print(f"\n❌ Failed to commit changes: {e}")
        con.rollback()
        con.close()
        return
    
    # Verify updates
    print()
    print("=" * 70)
    print("🔍 Verification")
    print("=" * 70)
    
    # Count items with image_url
    cur.execute("SELECT COUNT(*) FROM items WHERE image_url IS NOT NULL AND image_url != ''")
    with_images = cur.fetchone()[0]
    
    # Count items with buy_link
    cur.execute("SELECT COUNT(*) FROM items WHERE buy_link IS NOT NULL AND buy_link != ''")
    with_links = cur.fetchone()[0]
    
    print(f"📸 Items with images: {with_images}/{total_items}")
    print(f"🔗 Items with buy links: {with_links}/{total_items}")
    
    if with_images == total_items and with_links == total_items:
        print()
        print("✅ All items successfully updated!")
    else:
        print()
        print(f"⚠️  Warning: {total_items - with_images} items missing images")
        print(f"⚠️  Warning: {total_items - with_links} items missing links")
    
    # Show sample updated items
    print()
    print("=" * 70)
    print("📦 Sample Updated Items")
    print("=" * 70)
    
    cur.execute("""
        SELECT id, name, brand, category, price, image_url, buy_link
        FROM items 
        WHERE image_url IS NOT NULL
        ORDER BY RANDOM()
        LIMIT 3
    """)
    
    for idx, (item_id, name, brand, category, price, img, link) in enumerate(cur.fetchall(), 1):
        print(f"\n{idx}. {name}")
        print(f"   Brand: {brand}")
        print(f"   Category: {category}")
        print(f"   Price: ${price}")
        print(f"   Image: {img}")
        print(f"   Link: {link}")
    
    con.close()
    
    # Final instructions
    print()
    print("=" * 70)
    print("🎉 Update Complete!")
    print("=" * 70)
    print()
    print("📝 Next Steps:")
    print("  1. Restart your API:")
    print("     uvicorn app.main:app --reload --port 8000")
    print()
    print("  2. Test the API:")
    print("     http://localhost:8000/docs")
    print()
    print("  3. Verify images and links:")
    print("     http://localhost:8000/api/items/search?q=shirt")
    print()
    print("  4. Test outfit mapping:")
    print("     POST http://localhost:8000/api/items/map-outfit")
    print("     Body: {\"outfit_description\": \"casual outfit\", \"top_k\": 3}")
    print()
    print("💡 Note:")
    print("  - Images are high-quality placeholders from picsum.photos")
    print("  - Buy links point to brand websites or Google Shopping")
    print("  - Each item has a unique, consistent image")
    print("  - For production, replace with real product images")
    print()
    print("✅ Your database is now ready for frontend integration!")
    print("=" * 70)

if __name__ == "__main__":
    main()

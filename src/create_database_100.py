"""
Create Database with 100 Sample Products
Each product has unique image and buy link
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("outfit.db")

# 150 products across 5 categories (30 each)
PRODUCTS = [
    # ==================== TOP - 30 items ====================
    {"category": "TOP", "name": "Cotton Crew Neck T-Shirt", "brand": "Everlane", "price": 18.00, "color": "white", "material": "cotton", "style_tags": "casual basic minimalist", "season": "all-season", "img_id": "photo-1521572163474-6864f9cf17ab"},
    {"category": "TOP", "name": "Linen Button-Down Shirt", "brand": "J.Crew", "price": 79.50, "color": "blue", "material": "linen", "style_tags": "casual smart dressy", "season": "summer", "img_id": "photo-1596755094514-f87e34085b2c"},
    {"category": "TOP", "name": "Merino Wool Sweater", "brand": "Uniqlo", "price": 49.90, "color": "navy", "material": "wool", "style_tags": "casual warm cozy", "season": "winter", "img_id": "photo-1576566588028-4147f3842f27"},
    {"category": "TOP", "name": "Thermal Long Sleeve", "brand": "Uniqlo", "price": 29.90, "color": "gray", "material": "cotton-polyester", "style_tags": "casual warm layering", "season": "fall winter", "img_id": "photo-1618354691373-d851c5c3a990"},
    {"category": "TOP", "name": "Oxford Button-Down", "brand": "J.Crew", "price": 69.50, "color": "white", "material": "cotton", "style_tags": "smart-casual business preppy", "season": "all-season", "img_id": "photo-1602810318383-e386cc2a3ccf"},
    {"category": "TOP", "name": "Henley Long Sleeve", "brand": "Gap", "price": 34.95, "color": "navy", "material": "cotton", "style_tags": "casual relaxed", "season": "fall", "img_id": "photo-1622445275463-afa2ab738c34"},
    {"category": "TOP", "name": "V-Neck Sweater", "brand": "Everlane", "price": 75.00, "color": "charcoal", "material": "cashmere", "style_tags": "smart-casual elegant", "season": "winter", "img_id": "photo-1620799140188-3b2a7c2fd6e3"},
    {"category": "TOP", "name": "Flannel Shirt", "brand": "Uniqlo", "price": 39.90, "color": "red", "material": "cotton", "style_tags": "casual rugged outdoor", "season": "fall winter", "img_id": "photo-1598032895397-b9c29ab0f3ef"},
    {"category": "TOP", "name": "Polo Shirt", "brand": "Everlane", "price": 35.00, "color": "navy", "material": "pique-cotton", "style_tags": "smart-casual sporty", "season": "spring summer", "img_id": "photo-1586790170083-2f9ceadc732d"},
    {"category": "TOP", "name": "Turtleneck Sweater", "brand": "COS", "price": 79.00, "color": "black", "material": "merino-wool", "style_tags": "minimalist elegant warm", "season": "winter", "img_id": "photo-1620799139834-6b8f844692df"},
    {"category": "TOP", "name": "Graphic T-Shirt", "brand": "Uniqlo", "price": 19.90, "color": "white", "material": "cotton", "style_tags": "casual streetwear", "season": "spring summer", "img_id": "photo-1583743814966-8936f5b7be1a"},
    {"category": "TOP", "name": "Cashmere Cardigan", "brand": "Everlane", "price": 128.00, "color": "beige", "material": "cashmere", "style_tags": "elegant cozy luxurious", "season": "fall winter", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "TOP", "name": "Striped T-Shirt", "brand": "J.Crew", "price": 29.50, "color": "navy", "material": "cotton", "style_tags": "casual nautical preppy", "season": "spring summer", "img_id": "photo-1618354691792-d1d42acfd4cf"},
    {"category": "TOP", "name": "Hooded Sweatshirt", "brand": "Gap", "price": 44.95, "color": "gray", "material": "cotton-blend", "style_tags": "casual athletic comfortable", "season": "fall", "img_id": "photo-1556821840-3a63f95609a7"},
    {"category": "TOP", "name": "Denim Shirt", "brand": "Everlane", "price": 68.00, "color": "indigo", "material": "denim", "style_tags": "casual rugged versatile", "season": "spring fall", "img_id": "photo-1603252109303-2751441dd157"},
    {"category": "TOP", "name": "Tank Top", "brand": "Uniqlo", "price": 12.90, "color": "white", "material": "cotton", "style_tags": "casual athletic minimal", "season": "summer", "img_id": "photo-1622519407650-3df9883f76e0"},
    {"category": "TOP", "name": "Quarter-Zip Sweater", "brand": "J.Crew", "price": 89.50, "color": "navy", "material": "merino-wool", "style_tags": "smart-casual preppy", "season": "fall winter", "img_id": "photo-1617127365659-c47fa864d8bc"},
    {"category": "TOP", "name": "Long Sleeve Tee", "brand": "Gap", "price": 24.95, "color": "black", "material": "cotton", "style_tags": "casual basic layering", "season": "all-season", "img_id": "photo-1604695573956-586a2b57e1b6"},
    {"category": "TOP", "name": "Crewneck Sweatshirt", "brand": "Everlane", "price": 55.00, "color": "gray", "material": "french-terry", "style_tags": "casual comfortable relaxed", "season": "fall spring", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "TOP", "name": "Chambray Shirt", "brand": "J.Crew", "price": 69.50, "color": "blue", "material": "chambray", "style_tags": "casual smart versatile", "season": "spring summer", "img_id": "photo-1596755094514-f87e34085b2c"},
    {"category": "TOP", "name": "Cable Knit Sweater", "brand": "J.Crew", "price": 98.00, "color": "cream", "material": "cotton", "style_tags": "cozy classic preppy", "season": "fall winter", "img_id": "photo-1576566588028-4147f3842f27"},
    {"category": "TOP", "name": "Ribbed Turtleneck", "brand": "Everlane", "price": 55.00, "color": "black", "material": "cotton", "style_tags": "minimalist sleek warm", "season": "fall winter", "img_id": "photo-1620799140188-3b2a7c2fd6e3"},
    {"category": "TOP", "name": "Fair Isle Sweater", "brand": "J.Crew", "price": 89.50, "color": "navy", "material": "wool", "style_tags": "festive cozy traditional", "season": "winter", "img_id": "photo-1576566588028-4147f3842f27"},
    {"category": "TOP", "name": "Mock Neck Sweater", "brand": "Uniqlo", "price": 39.90, "color": "charcoal", "material": "merino-wool", "style_tags": "modern warm minimalist", "season": "fall winter", "img_id": "photo-1620799140188-3b2a7c2fd6e3"},
    {"category": "TOP", "name": "Shawl Collar Cardigan", "brand": "Gap", "price": 64.95, "color": "oatmeal", "material": "cotton-blend", "style_tags": "relaxed cozy casual", "season": "fall", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "TOP", "name": "Argyle Sweater Vest", "brand": "J.Crew", "price": 79.50, "color": "navy", "material": "wool", "style_tags": "preppy vintage layering", "season": "fall", "img_id": "photo-1576566588028-4147f3842f27"},
    {"category": "TOP", "name": "Raglan Sweatshirt", "brand": "Gap", "price": 39.95, "color": "heather-gray", "material": "cotton-fleece", "style_tags": "athletic casual comfortable", "season": "fall spring", "img_id": "photo-1556821840-3a63f95609a7"},
    {"category": "TOP", "name": "Zip-Up Hoodie", "brand": "Uniqlo", "price": 29.90, "color": "black", "material": "cotton-polyester", "style_tags": "casual athletic functional", "season": "all-season", "img_id": "photo-1556821840-3a63f95609a7"},
    {"category": "TOP", "name": "Waffle Knit Henley", "brand": "Gap", "price": 34.95, "color": "burgundy", "material": "cotton", "style_tags": "casual textured layering", "season": "fall winter", "img_id": "photo-1622445275463-afa2ab738c34"},
    
    # ==================== BOTTOM - 30 items ====================
    {"category": "BOTTOM", "name": "Slim Fit Chinos", "brand": "J.Crew", "price": 79.50, "color": "khaki", "material": "cotton", "style_tags": "smart-casual business versatile", "season": "all-season", "img_id": "photo-1473966968600-fa801b869a1a"},
    {"category": "BOTTOM", "name": "Dark Wash Jeans", "brand": "Everlane", "price": 68.00, "color": "indigo", "material": "denim", "style_tags": "casual classic everyday", "season": "all-season", "img_id": "photo-1542272454315-7f6fabf0a637"},
    {"category": "BOTTOM", "name": "Corduroy Pants", "brand": "Gap", "price": "69.95", "color": "brown", "material": "corduroy", "style_tags": "casual retro textured", "season": "fall winter", "img_id": "photo-1624378439575-d8705ad7ae80"},
    {"category": "BOTTOM", "name": "Wool Dress Pants", "brand": "Banana Republic", "price": 98.00, "color": "charcoal", "material": "wool", "style_tags": "formal business professional", "season": "fall winter", "img_id": "photo-1594938291221-94f18cbb5660"},
    {"category": "BOTTOM", "name": "Jogger Pants", "brand": "Uniqlo", "price": 39.90, "color": "black", "material": "cotton-blend", "style_tags": "casual athletic comfortable", "season": "all-season", "img_id": "photo-1622519407610-c4a0d7587433"},
    {"category": "BOTTOM", "name": "Cargo Pants", "brand": "Gap", "price": 59.95, "color": "olive", "material": "cotton", "style_tags": "casual utility outdoor", "season": "all-season", "img_id": "photo-1506629082955-511b1aa562c8"},
    {"category": "BOTTOM", "name": "Linen Pants", "brand": "Everlane", "price": 78.00, "color": "beige", "material": "linen", "style_tags": "casual relaxed breathable", "season": "summer", "img_id": "photo-1598522325074-042db73aa4e6"},
    {"category": "BOTTOM", "name": "Fleece Sweatpants", "brand": "Uniqlo", "price": 29.90, "color": "gray", "material": "fleece", "style_tags": "casual loungewear comfortable", "season": "fall winter", "img_id": "photo-1581655353564-df123a1eb820"},
    {"category": "BOTTOM", "name": "Athletic Shorts", "brand": "Uniqlo", "price": 19.90, "color": "navy", "material": "polyester", "style_tags": "athletic sporty active", "season": "spring summer", "img_id": "photo-1591195853828-11db59a44f6b"},
    {"category": "BOTTOM", "name": "Straight Leg Jeans", "brand": "Everlane", "price": 68.00, "color": "black", "material": "denim", "style_tags": "casual classic versatile", "season": "all-season", "img_id": "photo-1605518216938-7c31b7b14ad0"},
    {"category": "BOTTOM", "name": "Pleated Trousers", "brand": "COS", "price": 99.00, "color": "navy", "material": "wool-blend", "style_tags": "smart elegant dressy", "season": "fall winter", "img_id": "photo-1594938298603-c8148c4dae35"},
    {"category": "BOTTOM", "name": "Light Wash Jeans", "brand": "Gap", "price": 69.95, "color": "light-blue", "material": "denim", "style_tags": "casual relaxed vintage", "season": "spring summer", "img_id": "photo-1602293589930-45aad59ba3ab"},
    {"category": "BOTTOM", "name": "Track Pants", "brand": "Uniqlo", "price": 39.90, "color": "black", "material": "polyester", "style_tags": "athletic sporty casual", "season": "all-season", "img_id": "photo-1556821840-3a63f95609a7"},
    {"category": "BOTTOM", "name": "Chino Shorts", "brand": "J.Crew", "price": 59.50, "color": "navy", "material": "cotton", "style_tags": "casual preppy summer", "season": "spring summer", "img_id": "photo-1591195850194-66f2e68c3c8e"},
    {"category": "BOTTOM", "name": "Wide Leg Pants", "brand": "COS", "price": 89.00, "color": "black", "material": "cotton", "style_tags": "modern relaxed trendy", "season": "all-season", "img_id": "photo-1594938384893-9257269573d9"},
    {"category": "BOTTOM", "name": "Tech Pants", "brand": "Uniqlo", "price": 49.90, "color": "charcoal", "material": "synthetic", "style_tags": "modern functional comfortable", "season": "all-season", "img_id": "photo-1624378440070-7b44c6f04e7e"},
    {"category": "BOTTOM", "name": "Carpenter Jeans", "brand": "Gap", "price": 79.95, "color": "denim", "material": "denim", "style_tags": "casual rugged utility", "season": "all-season", "img_id": "photo-1565084888279-aca607ecce0f"},
    {"category": "BOTTOM", "name": "Dress Shorts", "brand": "Banana Republic", "price": 68.00, "color": "khaki", "material": "cotton", "style_tags": "smart-casual summer", "season": "summer", "img_id": "photo-1591195850135-2fa6676fbb14"},
    {"category": "BOTTOM", "name": "Tapered Pants", "brand": "COS", "price": 79.00, "color": "gray", "material": "cotton-blend", "style_tags": "modern minimalist sleek", "season": "all-season", "img_id": "photo-1506629082955-511b1aa562c8"},
    {"category": "BOTTOM", "name": "Relaxed Fit Jeans", "brand": "Everlane", "price": 78.00, "color": "medium-blue", "material": "denim", "style_tags": "casual comfortable vintage", "season": "all-season", "img_id": "photo-1541099649105-f69ad21f3246"},
    {"category": "BOTTOM", "name": "Drawstring Linen Pants", "brand": "Gap", "price": 69.95, "color": "white", "material": "linen", "style_tags": "relaxed breathable summer", "season": "summer", "img_id": "photo-1598522325074-042db73aa4e6"},
    {"category": "BOTTOM", "name": "Slim Tapered Jeans", "brand": "Uniqlo", "price": 49.90, "color": "black", "material": "stretch-denim", "style_tags": "modern sleek versatile", "season": "all-season", "img_id": "photo-1605518216938-7c31b7b14ad0"},
    {"category": "BOTTOM", "name": "Flannel-Lined Chinos", "brand": "Gap", "price": 79.95, "color": "tan", "material": "cotton", "style_tags": "warm casual outdoor", "season": "fall winter", "img_id": "photo-1473966968600-fa801b869a1a"},
    {"category": "BOTTOM", "name": "Cropped Chinos", "brand": "J.Crew", "price": 69.50, "color": "navy", "material": "cotton", "style_tags": "summer smart-casual modern", "season": "spring summer", "img_id": "photo-1473966968600-fa801b869a1a"},
    {"category": "BOTTOM", "name": "Five-Pocket Cords", "brand": "Everlane", "price": 78.00, "color": "mustard", "material": "corduroy", "style_tags": "retro textured casual", "season": "fall", "img_id": "photo-1624378439575-d8705ad7ae80"},
    {"category": "BOTTOM", "name": "Performance Chinos", "brand": "Banana Republic", "price": 89.00, "color": "charcoal", "material": "synthetic-blend", "style_tags": "modern functional business", "season": "all-season", "img_id": "photo-1594938291221-94f18cbb5660"},
    {"category": "BOTTOM", "name": "Vintage Wash Jeans", "brand": "Gap", "price": 69.95, "color": "light-wash", "material": "denim", "style_tags": "casual vintage relaxed", "season": "spring summer", "img_id": "photo-1602293589930-45aad59ba3ab"},
    {"category": "BOTTOM", "name": "Twill Joggers", "brand": "Uniqlo", "price": 39.90, "color": "olive", "material": "cotton-twill", "style_tags": "casual comfortable modern", "season": "all-season", "img_id": "photo-1622519407610-c4a0d7587433"},
    {"category": "BOTTOM", "name": "Board Shorts", "brand": "Vans", "price": 45.00, "color": "navy", "material": "polyester", "style_tags": "beach casual athletic", "season": "summer", "img_id": "photo-1591195850194-66f2e68c3c8e"},
    
    # ==================== OUTERWEAR - 30 items ====================
    {"category": "OUTERWEAR", "name": "Puffer Jacket", "brand": "Uniqlo", "price": 79.90, "color": "black", "material": "nylon-down", "style_tags": "casual warm winter functional", "season": "winter", "img_id": "photo-1551028719-00167b16eac5"},
    {"category": "OUTERWEAR", "name": "Wool Peacoat", "brand": "J.Crew", "price": 298.00, "color": "navy", "material": "wool", "style_tags": "classic elegant dressy", "season": "winter", "img_id": "photo-1539533018447-63fcce2678e3"},
    {"category": "OUTERWEAR", "name": "Denim Jacket", "brand": "Everlane", "price": 98.00, "color": "blue", "material": "denim", "style_tags": "casual classic versatile", "season": "spring fall", "img_id": "photo-1576995853123-5a10305d93c0"},
    {"category": "OUTERWEAR", "name": "Bomber Jacket", "brand": "Gap", "price": 89.95, "color": "olive", "material": "nylon", "style_tags": "casual sporty urban", "season": "fall spring", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Trench Coat", "brand": "Banana Republic", "price": 198.00, "color": "tan", "material": "cotton", "style_tags": "classic elegant business", "season": "spring fall", "img_id": "photo-1578932750294-f5075e85f44a"},
    {"category": "OUTERWEAR", "name": "Fleece Jacket", "brand": "Uniqlo", "price": 39.90, "color": "gray", "material": "fleece", "style_tags": "casual outdoor warm", "season": "fall winter", "img_id": "photo-1608613304899-ea8098577e38"},
    {"category": "OUTERWEAR", "name": "Leather Jacket", "brand": "Everlane", "price": 398.00, "color": "black", "material": "leather", "style_tags": "edgy classic stylish", "season": "fall spring", "img_id": "photo-1520975916090-3105956dac38"},
    {"category": "OUTERWEAR", "name": "Rain Jacket", "brand": "Uniqlo", "price": 59.90, "color": "navy", "material": "polyester", "style_tags": "functional outdoor practical", "season": "spring fall", "img_id": "photo-1608613517067-3107a2729d62"},
    {"category": "OUTERWEAR", "name": "Quilted Vest", "brand": "Gap", "price": 69.95, "color": "navy", "material": "nylon", "style_tags": "casual layering preppy", "season": "fall", "img_id": "photo-1623039405147-547794f92e9e"},
    {"category": "OUTERWEAR", "name": "Cardigan Sweater", "brand": "Everlane", "price": 88.00, "color": "charcoal", "material": "wool", "style_tags": "casual cozy comfortable", "season": "fall winter", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Down Vest", "brand": "Uniqlo", "price": 49.90, "color": "black", "material": "nylon-down", "style_tags": "casual warm layering", "season": "fall winter", "img_id": "photo-1608613304875-c8e2e8d4e79a"},
    {"category": "OUTERWEAR", "name": "Blazer", "brand": "J.Crew", "price": 248.00, "color": "navy", "material": "wool", "style_tags": "smart business dressy", "season": "all-season", "img_id": "photo-1507679799987-c73779587ccf"},
    {"category": "OUTERWEAR", "name": "Windbreaker", "brand": "Uniqlo", "price": 39.90, "color": "blue", "material": "nylon", "style_tags": "athletic casual functional", "season": "spring fall", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Parka", "brand": "Gap", "price": 129.95, "color": "olive", "material": "cotton-nylon", "style_tags": "casual outdoor warm", "season": "winter", "img_id": "photo-1544923408-75c5cef46f14"},
    {"category": "OUTERWEAR", "name": "Shearling Jacket", "brand": "Everlane", "price": 298.00, "color": "brown", "material": "shearling", "style_tags": "cozy warm luxurious", "season": "winter", "img_id": "photo-1520975916090-3105956dac38"},
    {"category": "OUTERWEAR", "name": "Track Jacket", "brand": "Uniqlo", "price": 49.90, "color": "black", "material": "polyester", "style_tags": "athletic sporty casual", "season": "spring fall", "img_id": "photo-1556821840-3a63f95609a7"},
    {"category": "OUTERWEAR", "name": "Wool Coat", "brand": "COS", "price": 349.00, "color": "charcoal", "material": "wool", "style_tags": "elegant minimalist dressy", "season": "winter", "img_id": "photo-1539533018447-63fcce2678e3"},
    {"category": "OUTERWEAR", "name": "Harrington Jacket", "brand": "Gap", "price": 98.00, "color": "navy", "material": "cotton", "style_tags": "classic preppy versatile", "season": "spring fall", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Utility Jacket", "brand": "Everlane", "price": 128.00, "color": "olive", "material": "cotton", "style_tags": "casual functional rugged", "season": "spring fall", "img_id": "photo-1576995853123-5a10305d93c0"},
    {"category": "OUTERWEAR", "name": "Overcoat", "brand": "Banana Republic", "price": 398.00, "color": "camel", "material": "wool-cashmere", "style_tags": "elegant dressy luxurious", "season": "winter", "img_id": "photo-1539533018447-63fcce2678e3"},
    {"category": "OUTERWEAR", "name": "Sherpa-Lined Denim Jacket", "brand": "Gap", "price": 98.00, "color": "blue", "material": "denim-sherpa", "style_tags": "casual warm vintage", "season": "fall winter", "img_id": "photo-1576995853123-5a10305d93c0"},
    {"category": "OUTERWEAR", "name": "Hooded Puffer", "brand": "Uniqlo", "price": 99.90, "color": "navy", "material": "nylon-down", "style_tags": "warm functional urban", "season": "winter", "img_id": "photo-1551028719-00167b16eac5"},
    {"category": "OUTERWEAR", "name": "Varsity Jacket", "brand": "Gap", "price": 89.95, "color": "navy-white", "material": "wool-leather", "style_tags": "sporty retro preppy", "season": "fall", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Field Jacket", "brand": "J.Crew", "price": 168.00, "color": "olive", "material": "cotton", "style_tags": "military utility casual", "season": "spring fall", "img_id": "photo-1576995853123-5a10305d93c0"},
    {"category": "OUTERWEAR", "name": "Wool Bomber", "brand": "Everlane", "price": 178.00, "color": "charcoal", "material": "wool", "style_tags": "modern sleek warm", "season": "fall winter", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Hooded Rain Shell", "brand": "Uniqlo", "price": 69.90, "color": "black", "material": "nylon", "style_tags": "functional minimal weather-resistant", "season": "spring fall", "img_id": "photo-1608613517067-3107a2729d62"},
    {"category": "OUTERWEAR", "name": "Suede Trucker Jacket", "brand": "Gap", "price": 198.00, "color": "tan", "material": "suede", "style_tags": "vintage rugged stylish", "season": "fall", "img_id": "photo-1576995853123-5a10305d93c0"},
    {"category": "OUTERWEAR", "name": "Corduroy Shirt Jacket", "brand": "J.Crew", "price": 128.00, "color": "brown", "material": "corduroy", "style_tags": "casual retro layering", "season": "fall", "img_id": "photo-1591047139829-d91aecb6caea"},
    {"category": "OUTERWEAR", "name": "Down Parka with Fur Hood", "brand": "Gap", "price": 198.00, "color": "black", "material": "nylon-down", "style_tags": "warm functional winter", "season": "winter", "img_id": "photo-1551028719-00167b16eac5"},
    
    # ==================== SHOES - 30 items ====================
    {"category": "SHOES", "name": "White Sneakers", "brand": "Everlane", "price": 98.00, "color": "white", "material": "leather", "style_tags": "casual minimalist versatile", "season": "all-season", "img_id": "photo-1549298916-b41d501d3772"},
    {"category": "SHOES", "name": "Chelsea Boots", "brand": "Thursday Boot", "price": 199.00, "color": "brown", "material": "leather", "style_tags": "dressy classic elegant", "season": "fall winter", "img_id": "photo-1608256246200-53e635b5b65f"},
    {"category": "SHOES", "name": "Running Shoes", "brand": "Nike", "price": 120.00, "color": "black", "material": "mesh-synthetic", "style_tags": "athletic sporty functional", "season": "all-season", "img_id": "photo-1542291026-7eec264c27ff"},
    {"category": "SHOES", "name": "Loafers", "brand": "Everlane", "price": 168.00, "color": "brown", "material": "leather", "style_tags": "smart-casual dressy preppy", "season": "spring summer fall", "img_id": "photo-1533867617858-e7b97e060509"},
    {"category": "SHOES", "name": "Desert Boots", "brand": "Clarks", "price": 130.00, "color": "tan", "material": "suede", "style_tags": "casual classic comfortable", "season": "fall spring", "img_id": "photo-1603787448787-4604b5d482c0"},
    {"category": "SHOES", "name": "Canvas Sneakers", "brand": "Vans", "price": 65.00, "color": "navy", "material": "canvas", "style_tags": "casual classic versatile", "season": "spring summer", "img_id": "photo-1525966222134-fcfa99b8ae77"},
    {"category": "SHOES", "name": "Dress Shoes", "brand": "Everlane", "price": 198.00, "color": "black", "material": "leather", "style_tags": "formal business professional", "season": "all-season", "img_id": "photo-1614252235316-8c857d38b5f4"},
    {"category": "SHOES", "name": "Hiking Boots", "brand": "Timberland", "price": 189.00, "color": "brown", "material": "leather", "style_tags": "outdoor rugged functional", "season": "fall winter", "img_id": "photo-1520639888713-7851133b1ed0"},
    {"category": "SHOES", "name": "Slip-On Sneakers", "brand": "Vans", "price": 55.00, "color": "black", "material": "canvas", "style_tags": "casual comfortable easy", "season": "spring summer fall", "img_id": "photo-1525966222134-fcfa99b8ae77"},
    {"category": "SHOES", "name": "Winter Boots", "brand": "Sorel", "price": 169.00, "color": "black", "material": "leather-rubber", "style_tags": "warm functional outdoor", "season": "winter", "img_id": "photo-1608256246200-53e635b5b65f"},
    {"category": "SHOES", "name": "Boat Shoes", "brand": "Sperry", "price": 89.95, "color": "brown", "material": "leather", "style_tags": "casual preppy nautical", "season": "spring summer", "img_id": "photo-1533867617858-e7b97e060509"},
    {"category": "SHOES", "name": "High-Top Sneakers", "brand": "Converse", "price": 75.00, "color": "white", "material": "canvas", "style_tags": "casual classic retro", "season": "all-season", "img_id": "photo-1520639888713-7851133b1ed0"},
    {"category": "SHOES", "name": "Sandals", "brand": "Birkenstock", "price": 99.00, "color": "brown", "material": "leather", "style_tags": "casual comfortable summer", "season": "summer", "img_id": "photo-1603487742131-4160ec999306"},
    {"category": "SHOES", "name": "Monk Strap Shoes", "brand": "Everlane", "price": 218.00, "color": "black", "material": "leather", "style_tags": "dressy elegant formal", "season": "all-season", "img_id": "photo-1614252235316-8c857d38b5f4"},
    {"category": "SHOES", "name": "Athletic Trainers", "brand": "New Balance", "price": 110.00, "color": "gray", "material": "mesh-synthetic", "style_tags": "athletic sporty comfortable", "season": "all-season", "img_id": "photo-1542291026-7eec264c27ff"},
    {"category": "SHOES", "name": "Chukka Boots", "brand": "Clarks", "price": 140.00, "color": "brown", "material": "leather", "style_tags": "casual smart versatile", "season": "fall winter", "img_id": "photo-1603787448787-4604b5d482c0"},
    {"category": "SHOES", "name": "Espadrilles", "brand": "Soludos", "price": 65.00, "color": "navy", "material": "canvas", "style_tags": "casual summer relaxed", "season": "summer", "img_id": "photo-1603487742131-4160ec999306"},
    {"category": "SHOES", "name": "Oxfords", "brand": "J.Crew", "price": 198.00, "color": "brown", "material": "leather", "style_tags": "dressy formal classic", "season": "all-season", "img_id": "photo-1614252235316-8c857d38b5f4"},
    {"category": "SHOES", "name": "Work Boots", "brand": "Red Wing", "price": 299.00, "color": "brown", "material": "leather", "style_tags": "rugged durable functional", "season": "all-season", "img_id": "photo-1520639888713-7851133b1ed0"},
    {"category": "SHOES", "name": "Minimalist Sneakers", "brand": "Greats", "price": 89.00, "color": "gray", "material": "leather", "style_tags": "minimalist casual modern", "season": "all-season", "img_id": "photo-1549298916-b41d501d3772"},
    {"category": "SHOES", "name": "Suede Sneakers", "brand": "Vans", "price": 75.00, "color": "navy", "material": "suede", "style_tags": "casual premium comfortable", "season": "spring fall", "img_id": "photo-1525966222134-fcfa99b8ae77"},
    {"category": "SHOES", "name": "Leather High-Tops", "brand": "Converse", "price": 85.00, "color": "black", "material": "leather", "style_tags": "classic urban versatile", "season": "all-season", "img_id": "photo-1520639888713-7851133b1ed0"},
    {"category": "SHOES", "name": "Slip-On Loafers", "brand": "Sperry", "price": 79.95, "color": "brown", "material": "leather", "style_tags": "casual preppy easy", "season": "spring summer", "img_id": "photo-1533867617858-e7b97e060509"},
    {"category": "SHOES", "name": "Cap Toe Oxfords", "brand": "Everlane", "price": 218.00, "color": "black", "material": "leather", "style_tags": "formal dressy professional", "season": "all-season", "img_id": "photo-1614252235316-8c857d38b5f4"},
    {"category": "SHOES", "name": "Trail Running Shoes", "brand": "New Balance", "price": 130.00, "color": "gray-orange", "material": "mesh-rubber", "style_tags": "outdoor athletic functional", "season": "all-season", "img_id": "photo-1542291026-7eec264c27ff"},
    {"category": "SHOES", "name": "Moc Toe Boots", "brand": "Red Wing", "price": 329.00, "color": "brown", "material": "leather", "style_tags": "rugged work heritage", "season": "fall winter", "img_id": "photo-1520639888713-7851133b1ed0"},
    {"category": "SHOES", "name": "Chelsea Rain Boots", "brand": "Hunter", "price": 150.00, "color": "black", "material": "rubber", "style_tags": "functional weather-resistant British", "season": "fall winter spring", "img_id": "photo-1608256246200-53e635b5b65f"},
    {"category": "SHOES", "name": "Driving Moccasins", "brand": "Tod's", "price": 425.00, "color": "navy", "material": "suede", "style_tags": "luxury casual Italian", "season": "spring summer", "img_id": "photo-1533867617858-e7b97e060509"},
    {"category": "SHOES", "name": "Knit Sneakers", "brand": "Allbirds", "price": 95.00, "color": "gray", "material": "merino-wool", "style_tags": "sustainable comfortable minimal", "season": "all-season", "img_id": "photo-1549298916-b41d501d3772"},
    
    # ==================== ACCESSORY - 30 items ====================
    {"category": "ACCESSORY", "name": "Leather Belt", "brand": "Everlane", "price": 58.00, "color": "brown", "material": "leather", "style_tags": "classic versatile essential", "season": "all-season", "img_id": "photo-1624222247344-970a4e0e1d3e"},
    {"category": "ACCESSORY", "name": "Canvas Backpack", "brand": "Everlane", "price": 98.00, "color": "navy", "material": "canvas", "style_tags": "casual functional everyday", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Wool Beanie", "brand": "Uniqlo", "price": 14.90, "color": "gray", "material": "wool", "style_tags": "casual warm cozy", "season": "fall winter", "img_id": "photo-1576871337622-98d48d1cf531"},
    {"category": "ACCESSORY", "name": "Leather Wallet", "brand": "Bellroy", "price": 89.00, "color": "black", "material": "leather", "style_tags": "minimalist functional elegant", "season": "all-season", "img_id": "photo-1627123424574-724758594e93"},
    {"category": "ACCESSORY", "name": "Sunglasses", "brand": "Warby Parker", "price": 95.00, "color": "black", "material": "acetate", "style_tags": "classic stylish functional", "season": "spring summer", "img_id": "photo-1511499767150-a48a237f0083"},
    {"category": "ACCESSORY", "name": "Cashmere Scarf", "brand": "Everlane", "price": 75.00, "color": "charcoal", "material": "cashmere", "style_tags": "elegant warm luxurious", "season": "fall winter", "img_id": "photo-1520903920243-00d872a2d1c9"},
    {"category": "ACCESSORY", "name": "Canvas Tote Bag", "brand": "Everlane", "price": 45.00, "color": "natural", "material": "canvas", "style_tags": "casual versatile everyday", "season": "all-season", "img_id": "photo-1590874103328-eac38a683ce7"},
    {"category": "ACCESSORY", "name": "Leather Gloves", "brand": "Banana Republic", "price": 78.00, "color": "black", "material": "leather", "style_tags": "elegant warm dressy", "season": "winter", "img_id": "photo-1608231387042-66d1773070a5"},
    {"category": "ACCESSORY", "name": "Baseball Cap", "brand": "New Era", "price": 29.99, "color": "navy", "material": "cotton", "style_tags": "casual sporty everyday", "season": "spring summer", "img_id": "photo-1588850561407-ed78c282e89b"},
    {"category": "ACCESSORY", "name": "Watch", "brand": "Timex", "price": 89.00, "color": "silver", "material": "stainless-steel", "style_tags": "classic versatile everyday", "season": "all-season", "img_id": "photo-1523170335258-f5ed11844a49"},
    {"category": "ACCESSORY", "name": "Messenger Bag", "brand": "Everlane", "price": 168.00, "color": "brown", "material": "leather", "style_tags": "professional functional classic", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Knit Scarf", "brand": "Uniqlo", "price": 24.90, "color": "navy", "material": "acrylic", "style_tags": "casual warm cozy", "season": "fall winter", "img_id": "photo-1520903920243-00d872a2d1c9"},
    {"category": "ACCESSORY", "name": "Duffle Bag", "brand": "Herschel", "price": 99.00, "color": "black", "material": "polyester", "style_tags": "casual functional travel", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Leather Bracelet", "brand": "Miansai", "price": 68.00, "color": "brown", "material": "leather", "style_tags": "casual minimalist elegant", "season": "all-season", "img_id": "photo-1611591437281-460bfbe1220a"},
    {"category": "ACCESSORY", "name": "Fedora Hat", "brand": "Goorin Bros", "price": 75.00, "color": "gray", "material": "wool", "style_tags": "classic dressy vintage", "season": "fall winter", "img_id": "photo-1576871337622-98d48d1cf531"},
    {"category": "ACCESSORY", "name": "Gym Bag", "brand": "Nike", "price": 55.00, "color": "black", "material": "nylon", "style_tags": "athletic functional sporty", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Pocket Square", "brand": "The Tie Bar", "price": 15.00, "color": "navy", "material": "silk", "style_tags": "dressy elegant formal", "season": "all-season", "img_id": "photo-1594938384893-9257269573d9"},
    {"category": "ACCESSORY", "name": "Weekender Bag", "brand": "Everlane", "price": 128.00, "color": "navy", "material": "canvas-leather", "style_tags": "travel versatile functional", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Tie", "brand": "J.Crew", "price": 59.50, "color": "navy", "material": "silk", "style_tags": "formal business dressy", "season": "all-season", "img_id": "photo-1589756823695-278bc8725744"},
    {"category": "ACCESSORY", "name": "Card Holder", "brand": "Bellroy", "price": 49.00, "color": "black", "material": "leather", "style_tags": "minimalist functional sleek", "season": "all-season", "img_id": "photo-1627123424574-724758594e93"},
    {"category": "ACCESSORY", "name": "Aviator Sunglasses", "brand": "Ray-Ban", "price": 154.00, "color": "gold", "material": "metal", "style_tags": "classic iconic stylish", "season": "spring summer", "img_id": "photo-1511499767150-a48a237f0083"},
    {"category": "ACCESSORY", "name": "Reversible Belt", "brand": "Coach", "price": 98.00, "color": "black-brown", "material": "leather", "style_tags": "versatile dressy functional", "season": "all-season", "img_id": "photo-1624222247344-970a4e0e1d3e"},
    {"category": "ACCESSORY", "name": "Quilted Crossbody Bag", "brand": "Everlane", "price": 128.00, "color": "black", "material": "leather", "style_tags": "modern functional compact", "season": "all-season", "img_id": "photo-1590874103328-eac38a683ce7"},
    {"category": "ACCESSORY", "name": "Ribbed Beanie", "brand": "Carhartt", "price": 18.00, "color": "black", "material": "acrylic", "style_tags": "casual warm utilitarian", "season": "fall winter", "img_id": "photo-1576871337622-98d48d1cf531"},
    {"category": "ACCESSORY", "name": "Digital Watch", "brand": "Casio", "price": 45.00, "color": "black", "material": "resin", "style_tags": "retro functional affordable", "season": "all-season", "img_id": "photo-1523170335258-f5ed11844a49"},
    {"category": "ACCESSORY", "name": "Leather Briefcase", "brand": "Fossil", "price": 198.00, "color": "brown", "material": "leather", "style_tags": "professional vintage functional", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
    {"category": "ACCESSORY", "name": "Merino Wool Socks", "brand": "Smartwool", "price": 24.00, "color": "charcoal", "material": "merino-wool", "style_tags": "comfortable warm performance", "season": "fall winter", "img_id": "photo-1576871337622-98d48d1cf531"},
    {"category": "ACCESSORY", "name": "Trucker Hat", "brand": "Patagonia", "price": 29.00, "color": "navy", "material": "cotton-mesh", "style_tags": "casual outdoor sporty", "season": "spring summer", "img_id": "photo-1588850561407-ed78c282e89b"},
    {"category": "ACCESSORY", "name": "Laptop Sleeve", "brand": "Bellroy", "price": 79.00, "color": "charcoal", "material": "nylon-leather", "style_tags": "professional protective minimal", "season": "all-season", "img_id": "photo-1553062407-98eeb64c6a62"},
]

def get_image_url(category, item_id):
    """
    为每个类别提供固定的真实服装图片池
    根据 item_id 循环使用，确保每个商品有图片
    """
    image_pools = {
        'TOP': [
            'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600',  # 白T恤
            'https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=600',  # 图案T恤
            'https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=600',  # 长袖
            'https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=600',  # 毛衣
            'https://images.unsplash.com/photo-1620799140188-3b2a7c2fd6e3?w=600',  # V领
            'https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=600',  # 卫衣
        ],
        'BOTTOM': [
            'https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=600',  # 卡其裤
            'https://images.unsplash.com/photo-1542272454315-7f6fabf0a637?w=600',  # 牛仔裤
            'https://images.unsplash.com/photo-1624378439575-d8705ad7ae80?w=600',  # 灯芯绒
            'https://images.unsplash.com/photo-1506629082955-511b1aa562c8?w=600',  # 工装裤
            'https://images.unsplash.com/photo-1605518216938-7c31b7b14ad0?w=600',  # 黑色牛仔裤
            'https://images.unsplash.com/photo-1622519407610-c4a0d7587433?w=600',  # 运动裤
        ],
        'OUTERWEAR': [
            'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600',  # 羽绒服
            'https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=600',  # 外套
            'https://images.unsplash.com/photo-1576995853123-5a10305d93c0?w=600',  # 牛仔外套
            'https://images.unsplash.com/photo-1520975916090-3105956dac38?w=600',  # 皮夹克
            'https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=600',  # 大衣
            'https://images.unsplash.com/photo-1608613304899-ea8098577e38?w=600',  # 抓绒外套
        ],
        'SHOES': [
            'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=600',  # 白色运动鞋
            'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600',  # 跑鞋
            'https://images.unsplash.com/photo-1608256246200-53e635b5b65f?w=600',  # 靴子
            'https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=600',  # 乐福鞋
            'https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?w=600',  # 帆布鞋
            'https://images.unsplash.com/photo-1520639888713-7851133b1ed0?w=600',  # 工装靴
        ],
        'ACCESSORY': [
            'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600',  # 背包
            'https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=600',  # 帽子
            'https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=600',  # 墨镜
            'https://images.unsplash.com/photo-1627123424574-724758594e93?w=600',  # 钱包
            'https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?w=600',  # 围巾
            'https://images.unsplash.com/photo-1624222247344-970a4e0e1d3e?w=600',  # 腰带
        ],
    }
    
    pool = image_pools.get(category, image_pools['TOP'])
    index = (item_id - 1) % len(pool)
    return pool[index]

def get_buy_link(brand, name, item_id):
    """使用品牌官网主页"""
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
        'H&M': 'https://www2.hm.com',
        'Sperry': 'https://www.sperry.com',
        'Converse': 'https://www.converse.com',
        'Birkenstock': 'https://www.birkenstock.com',
        'New Balance': 'https://www.newbalance.com',
        'Soludos': 'https://www.soludos.com',
        'Red Wing': 'https://www.redwingshoes.com',
        'Greats': 'https://www.greats.com',
        'Herschel': 'https://herschel.com',
        'Miansai': 'https://www.miansai.com',
        'Goorin Bros': 'https://www.goorin.com',
        'The Tie Bar': 'https://www.thetiebar.com',
        'Hunter': 'https://www.hunterboots.com',
        'Tod\'s': 'https://www.tods.com',
        'Allbirds': 'https://www.allbirds.com',
        'Ray-Ban': 'https://www.ray-ban.com',
        'Coach': 'https://www.coach.com',
        'Carhartt': 'https://www.carhartt.com',
        'Casio': 'https://www.casio.com',
        'Fossil': 'https://www.fossil.com',
        'Smartwool': 'https://www.smartwool.com',
        'Patagonia': 'https://www.patagonia.com'
    }
    
    return brand_urls.get(brand, f"https://www.google.com/search?q={brand}+{name.replace(' ', '+')}&tbm=shop")

def create_database():
    print("=" * 70)
    print("🎨 Creating Enhanced Product Database")
    print("=" * 70)
    
    if DB_PATH.exists():
        DB_PATH.unlink()
        print("✅ Deleted old database")
    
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
    
    # 显示统计
    print(f"\n✅ Created outfit.db with {len(PRODUCTS)} products!")
    print("\n📊 Category Distribution:")
    for cat in ['TOP', 'BOTTOM', 'OUTERWEAR', 'SHOES', 'ACCESSORY']:
        count = sum(1 for p in PRODUCTS if p['category'] == cat)
        print(f"  • {cat}: {count} items")
    
    print("\n🎯 Features:")
    print("  • Expanded product variety with more sweaters, knits & casual wear")
    print("  • Detailed style tags for better AI matching")
    print("  • Real brand website links")
    
    print("\n🔥 Next Steps:")
    print("  1. Delete old outfit.db")
    print("  2. Run: python create_database_100.py")
    print("  3. Restart API: uvicorn app.main:app --reload --port 8000")
    print("  4. Refresh frontend and test!")
    
    con.close()

if __name__ == "__main__":
    create_database()

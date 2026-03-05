import sys
import os

# 🔥 关键修改：因为文件在 src/app/ 里，我们需要向上退一级到 src/
# 这样才能正确识别 "from app.db import..."
current_dir = os.path.dirname(os.path.abspath(__file__)) # .../src/app
parent_dir = os.path.dirname(current_dir)              # .../src
sys.path.append(parent_dir)

from app.db import engine
from sqlmodel import Session, select
# 尝试导入 Item 模型 (兼容不同命名)
try:
    from app.models import Item
except ImportError:
    # 如果 models.py 被改名了，尝试用 app.model_user 或 app.models.item
    try:
        from app.model_user import Item
    except:
        from app.models.item import Item

def seed():
    print("🌱 [Seeding] 正在初始化商品数据...")
    
    # 这一步会自动创建 Item 表（如果不存在）
    # 注意：这里假设你已经在 main.py 的 lifespan 里做过 create_all 了
    # 如果没有，这里可以临时加一句 SQLModel.metadata.create_all(engine)
    
    # === 定义写死的数据 (Hardcoded Data) ===
    items = [
        # --- TOPS (上装) ---
        Item(category="TOP", name="Classic White Tee", color="white", material="cotton", price=25.0, style_tags="casual,minimalist", image_url="https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=500", buy_link="#"),
        Item(category="TOP", name="Navy Silk Blouse", color="navy", material="silk", price=89.0, style_tags="business,elegant", image_url="https://images.unsplash.com/photo-1598554747436-c9293d6a588f?w=500", buy_link="#"),
        Item(category="TOP", name="Beige Wool Sweater", color="beige", material="wool", price=55.0, style_tags="warm,vintage", image_url="https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=500", buy_link="#"),
        Item(category="TOP", name="Black Graphic T-Shirt", color="black", material="cotton", price=35.0, style_tags="street,cool", image_url="https://images.unsplash.com/photo-1503341504253-dff4815485f1?w=500", buy_link="#"),
        
        # --- BOTTOMS (下装) ---
        Item(category="BOTTOM", name="Blue Denim Jeans", color="blue", material="denim", price=60.0, style_tags="casual,street", image_url="https://images.unsplash.com/photo-1542272604-787c3835535d?w=500", buy_link="#"),
        Item(category="BOTTOM", name="Black Trousers", color="black", material="polyester", price=75.0, style_tags="business,formal", image_url="https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=500", buy_link="#"),
        Item(category="BOTTOM", name="Khaki Chinos", color="khaki", material="cotton", price=45.0, style_tags="casual,smart", image_url="https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=500", buy_link="#"),
        
        # --- OUTERWEAR (外套) ---
        Item(category="OUTERWEAR", name="Leather Biker Jacket", color="black", material="leather", price=150.0, style_tags="cool,street", image_url="https://images.unsplash.com/photo-1551028719-00167b16eac5?w=500", buy_link="#"),
        Item(category="OUTERWEAR", name="Camel Trench Coat", color="camel", material="cotton", price=120.0, style_tags="classic,business", image_url="https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=500", buy_link="#"),
        Item(category="OUTERWEAR", name="Navy Puffer Jacket", color="navy", material="synthetic", price=95.0, style_tags="winter,sporty", image_url="https://images.unsplash.com/photo-1544923246-77307dd628b5?w=500", buy_link="#"),
        
        # --- SHOES (鞋子) ---
        Item(category="SHOES", name="White Sneakers", color="white", material="leather", price=85.0, style_tags="sporty,casual", image_url="https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500", buy_link="#"),
        Item(category="SHOES", name="Black Boots", color="black", material="leather", price=110.0, style_tags="winter,cool", image_url="https://images.unsplash.com/photo-1608256246200-53e635b5b65f?w=500", buy_link="#"),
    ]

    with Session(engine) as session:
        # 检查是否已有数据
        try:
            existing = session.exec(select(Item)).first()
            if existing:
                print("⚠️ 数据库中已有商品数据，跳过填充。")
                return
        except Exception as e:
            print(f"⚠️ 表可能还未创建，或者查询出错: {e}")
            print("👉 请先确保运行过后端 (uvicorn)，让它自动建表。")
            return

        # 批量添加
        for item in items:
            session.add(item)
        
        session.commit()
        print(f"✅ 成功添加了 {len(items)} 件商品！数据库准备就绪。")

if __name__ == "__main__":
    seed()
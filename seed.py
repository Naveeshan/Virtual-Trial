import os
import sys
import shutil

# Setup Django Environment
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'virtual_trial_shop.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Category, Product, Review
from transparentizer import make_background_transparent

def seed_database():
    print("==========================================================================")
    print("Aura Premium E-Commerce - Redesigned Database Seeder Initiating...")
    print("==========================================================================")
    
    # 1. Structure Media Directories
    print("[1/5] Structuring media upload directories...")
    os.makedirs('media/categories', exist_ok=True)
    os.makedirs('media/products', exist_ok=True)
    os.makedirs('media/tryon', exist_ok=True)
    os.makedirs('core/static/images', exist_ok=True)

    # Generated Brain Source Files (Absolute Paths)
    brain_dir = "C:/Users/Lenovo/.gemini/antigravity/brain/9c4f88cb-3990-47ed-bea8-ceeeadaa22de"
    generated_assets = {
        'portrait': os.path.join(brain_dir, 'model_portrait_1779027621086.png'),
        'aviator': os.path.join(brain_dir, 'aviator_isolated_1779027637856.png'),
        'goldrims': os.path.join(brain_dir, 'goldrims_isolated_1779027655219.png'),
        'fedora': os.path.join(brain_dir, 'fedora_isolated_1779027678032.png'),
        'necklace': os.path.join(brain_dir, 'necklace_isolated_1779027696629.png'),
        'shirt': os.path.join(brain_dir, 'shirt_isolated_1779027715825.png'),
    }

    # Verify generated assets exist before proceeding
    for k, path in generated_assets.items():
        if not os.path.exists(path):
            print(f"CRITICAL ERROR: Generated asset '{k}' not found at {path}!")
            print("Please regenerate this image before running seed script.")
            sys.exit(1)

    # 2. Deploy human model preview portrait
    print("[2/5] Deploying premium model portrait to media & static standby assets...")
    shutil.copy2(generated_assets['portrait'], 'media/model_portrait.png')
    shutil.copy2(generated_assets['portrait'], 'core/static/images/model_portrait.png')
    print("  + Copied model portrait to static/images and media folder.")

    # 3. Transparentize and Deploy Product Assets
    print("[3/5] Processing white-background removal to create isolated product PNGs...")
    
    # We will process each product through our PIL transparentizer
    products_to_process = {
        'aviator': {
            'disp': 'media/products/retro-aviator-blue.png',
            'try': 'media/tryon/retro-aviator-blue.png',
            'tolerance': 40
        },
        'goldrims': {
            'disp': 'media/products/luxury-round-gold.png',
            'try': 'media/tryon/luxury-round-gold.png',
            'tolerance': 40
        },
        'fedora': {
            'disp': 'media/products/crimson-fedora-hat.png',
            'try': 'media/tryon/crimson-fedora-hat.png',
            'tolerance': 30
        },
        'necklace': {
            'disp': 'media/products/emerald-pendant-necklace.png',
            'try': 'media/tryon/emerald-pendant-necklace.png',
            'tolerance': 35
        },
        'shirt': {
            'disp': 'media/products/classic-indigo-shirt.png',
            'try': 'media/tryon/classic-indigo-shirt.png',
            'tolerance': 35
        }
    }

    for key, paths in products_to_process.items():
        src = generated_assets[key]
        # Make transparent PNG for main display
        make_background_transparent(src, paths['disp'], tolerance=paths['tolerance'])
        # Make transparent PNG for canvas overlays
        make_background_transparent(src, paths['try'], tolerance=paths['tolerance'])

    # Setup Category Placeholders (Using premium transparent product mockups)
    shutil.copy2('media/products/retro-aviator-blue.png', 'media/categories/glasses.png')
    shutil.copy2('media/products/crimson-fedora-hat.png', 'media/categories/hats.png')
    shutil.copy2('media/products/classic-indigo-shirt.png', 'media/categories/clothes.png')
    shutil.copy2('media/products/emerald-pendant-necklace.png', 'media/categories/accessories.png')

    # 4. Create Default Superuser
    print("[4/5] Setting up default Admin Superuser credentials...")
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        admin_user = User.objects.create_superuser('admin', 'admin@aura.com', 'adminpass')
        admin_user.first_name = "Aura"
        admin_user.last_name = "Administrator"
        admin_user.save()
        print("  + Superuser 'admin' created successfully! (Password: adminpass)")
    else:
        print("  - Superuser 'admin' already registered, skipping creation.")

    # 5. Seed Category Objects
    print("[5/5] Registering e-commerce category structure...")
    categories_data = [
        {'name': 'Glasses', 'slug': 'glasses', 'image': 'categories/glasses.png'},
        {'name': 'Hats', 'slug': 'hats', 'image': 'categories/hats.png'},
        {'name': 'Clothes', 'slug': 'clothes', 'image': 'categories/clothes.png'},
        {'name': 'Accessories', 'slug': 'accessories', 'image': 'categories/accessories.png'},
    ]

    categories_objs = {}
    for cat in categories_data:
        obj, created = Category.objects.get_or_create(slug=cat['slug'], defaults={
            'name': cat['name'],
            'image': cat['image']
        })
        categories_objs[cat['slug']] = obj
        if not created:
            # Update image path just in case
            obj.image = cat['image']
            obj.save()
            print(f"  - Category {cat['name']} updated.")
        else:
            print(f"  + Created Category: {cat['name']}")

    # 6. Seed Premium Photorealistic Products
    print("\n[INFO] Injecting Lenskart-style luxury catalog items...")
    products_data = [
        # Glasses - Sunglasses
        {
            'name': 'Aura Titan Aviators',
            'slug': 'retro-aviator-blue',
            'description': 'High-end Lenskart-inspired aviator sunglasses featuring a metallic titanium silver double-bridge wireframe. Lenses are equipped with premium cyber-blue UV400 filters to deliver unmatched optical clarity and glare suppression.',
            'price': 135.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 12,
            'featured': True,
        },
        {
            'name': 'Emerald Titan Aviators',
            'slug': 'retro-aviator-emerald',
            'description': 'Luxury aviator sunglasses with a gold metallic double-bridge frame and premium emerald-green tinted polarized lenses, providing outstanding contrast and a premium fashion presence.',
            'price': 145.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 9,
            'featured': False,
        },
        {
            'name': 'Amber Classic Aviators',
            'slug': 'retro-aviator-amber',
            'description': 'Classic wireframe aviator sunglasses crafted with a bronze-toned chassis and retro amber-brown tinted lenses. Offers warm-tone polarization and high-end styling.',
            'price': 125.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 14,
            'featured': False,
        },
        {
            'name': 'Rose Ruby Aviators',
            'slug': 'retro-aviator-ruby',
            'description': 'Trendy, sleek titanium sunglasses offering rose-ruby gold frames and warm pink gradient lenses. Offers high UV400 protection and a sophisticated modern luxury aesthetic.',
            'price': 155.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 6,
            'featured': True,
        },
        {
            'name': 'Midnight Stealth Aviators',
            'slug': 'retro-aviator-black',
            'description': 'Tactical-grade matte obsidian aviator frames coupled with dark polar-smoke lenses. Unparalleled UV block-out and a commanding minimalist profile.',
            'price': 165.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 8,
            'featured': False,
        },
        {
            'name': 'Sunset Gold Aviators',
            'slug': 'retro-aviator-gold',
            'description': 'Gleaming 24k gold-plated double-bridge aviator frames with mirror sunset-yellow reflective lenses, capturing warm evening light reflections.',
            'price': 175.00,
            'category': 'glasses',
            'brand': 'TITAN AURA',
            'image': 'products/retro-aviator-blue.png',
            'tryon_image': 'tryon/retro-aviator-blue.png',
            'tryon_type': 'glasses',
            'stock': 5,
            'featured': True,
        },
        # Glasses - Eyeglasses
        {
            'name': 'Premium Gold Round Rims',
            'slug': 'luxury-round-gold',
            'description': 'Slim, circular golden wireframe reading glasses designed for supreme comfort. The ultra-lightweight architecture is paired with polished transparent lenses and blue-light reflection filters.',
            'price': 159.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 8,
            'featured': True,
        },
        {
            'name': 'Rose Gold Round Rims',
            'slug': 'luxury-round-rose',
            'description': 'Ultra-fine round optical specs featuring a delicate rose gold wireframe and smart transparent lenses with dynamic anti-glare coatings.',
            'price': 169.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 11,
            'featured': False,
        },
        {
            'name': 'Platinum Silver Round Rims',
            'slug': 'luxury-round-silver',
            'description': 'Lightweight medical-grade platinum circular frames. Precision-engineered temples combined with blue-light block filters for active digital workers.',
            'price': 149.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 15,
            'featured': False,
        },
        {
            'name': 'Onyx Black Circular Rims',
            'slug': 'luxury-round-black',
            'description': 'Sleek matte-black stainless steel circular rims. Elegant modern structure, ideal for adding sharp geometric clarity to soft facial lines.',
            'price': 139.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 14,
            'featured': False,
        },
        {
            'name': 'Tortoise Shell Classic Rims',
            'slug': 'luxury-round-tortoise',
            'description': 'Vintage-inspired tortoise acetate circular optical frames. Durable acetate composition paired with comfortable nose pads and transparent lenses.',
            'price': 179.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 7,
            'featured': True,
        },
        {
            'name': 'Titan Edge Circular Rims',
            'slug': 'luxury-round-titan',
            'description': 'Premium gunmetal-gray pure titanium optical glasses, offering unmatched tensile strength and flexible hinges. Truly a high-end luxury investment.',
            'price': 189.00,
            'category': 'glasses',
            'brand': 'LENSKART LUXE',
            'image': 'products/luxury-round-gold.png',
            'tryon_image': 'tryon/luxury-round-gold.png',
            'tryon_type': 'glasses',
            'stock': 6,
            'featured': False,
        },
        # Hats
        {
            'name': 'Wool Slate Fedora Hat',
            'slug': 'crimson-fedora-hat',
            'description': 'Production-level slate gray wool fedora hat decorated with a premium deep crimson ribbon bow band. Adds structural elegance and clean modern silhouette lines to any luxury outfit.',
            'price': 85.00,
            'category': 'hats',
            'brand': 'STETSON LUX',
            'image': 'products/crimson-fedora-hat.png',
            'tryon_image': 'tryon/crimson-fedora-hat.png',
            'tryon_type': 'hat',
            'stock': 15,
            'featured': True,
        },
        {
            'name': 'Midnight Charcoal Fedora',
            'slug': 'charcoal-fedora-hat',
            'description': 'Premium all-black matte charcoal felt fedora hat. Designed with a wide structured brim and matching double-stitch fabric band.',
            'price': 95.00,
            'category': 'hats',
            'brand': 'STETSON LUX',
            'image': 'products/crimson-fedora-hat.png',
            'tryon_image': 'tryon/crimson-fedora-hat.png',
            'tryon_type': 'hat',
            'stock': 10,
            'featured': False,
        },
        {
            'name': 'Ivory Cream Straw Fedora',
            'slug': 'ivory-fedora-hat',
            'description': 'Lightweight ivory cream paper straw weave fedora, decorated with a smooth tan leather ribbon band. Perfect for summer and resort styling.',
            'price': 75.00,
            'category': 'hats',
            'brand': 'STETSON LUX',
            'image': 'products/crimson-fedora-hat.png',
            'tryon_image': 'tryon/crimson-fedora-hat.png',
            'tryon_type': 'hat',
            'stock': 12,
            'featured': False,
        },
        {
            'name': 'Royal Navy Wool Fedora',
            'slug': 'navy-fedora-hat',
            'description': 'Rich dark-navy brushed wool fedora featuring a stylish braided gold-buckle band. Sophisticated styling for premium winter outfits.',
            'price': 110.00,
            'category': 'hats',
            'brand': 'STETSON LUX',
            'image': 'products/crimson-fedora-hat.png',
            'tryon_image': 'tryon/crimson-fedora-hat.png',
            'tryon_type': 'hat',
            'stock': 8,
            'featured': True,
        },
        {
            'name': 'Forest Green Alpine Fedora',
            'slug': 'alpine-fedora-hat',
            'description': 'Sophisticated deep hunter green felt fedora hat with a rustic brown leather accent strip. Brings vintage outdoor luxury into modern settings.',
            'price': 105.00,
            'category': 'hats',
            'brand': 'STETSON LUX',
            'image': 'products/crimson-fedora-hat.png',
            'tryon_image': 'tryon/crimson-fedora-hat.png',
            'tryon_type': 'hat',
            'stock': 9,
            'featured': False,
        },
        # Accessories
        {
            'name': 'Teardrop Emerald Gold Pendant',
            'slug': 'emerald-pendant-necklace',
            'description': 'A stunning 24k gold-plated beaded chain necklace fitted with an exquisite emerald teardrop pendant. Captures overhead studio lighting and reflections with mesmerizing gemstone shine.',
            'price': 240.00,
            'category': 'accessories',
            'brand': 'TIFFANY ELITE',
            'image': 'products/emerald-pendant-necklace.png',
            'tryon_image': 'tryon/emerald-pendant-necklace.png',
            'tryon_type': 'accessory',
            'stock': 5,
            'featured': True,
        },
        {
            'name': 'Imperial Ruby Heart Choker',
            'slug': 'ruby-pendant-necklace',
            'description': 'Exquisite 24k gold-plated necklace with a center heart-cut polished crimson ruby gemstone. Reflects high brilliance and premium craftsmanship.',
            'price': 260.00,
            'category': 'accessories',
            'brand': 'TIFFANY ELITE',
            'image': 'products/emerald-pendant-necklace.png',
            'tryon_image': 'tryon/emerald-pendant-necklace.png',
            'tryon_type': 'accessory',
            'stock': 4,
            'featured': True,
        },
        {
            'name': 'Marquise Sapphire Silver Chain',
            'slug': 'sapphire-pendant-necklace',
            'description': 'Dazzling platinum-plated fine link chain necklace showing a brilliant marquise-cut sapphire blue pendant stone. Delivers sharp deep ocean-blue light reflections.',
            'price': 285.00,
            'category': 'accessories',
            'brand': 'TIFFANY ELITE',
            'image': 'products/emerald-pendant-necklace.png',
            'tryon_image': 'tryon/emerald-pendant-necklace.png',
            'tryon_type': 'accessory',
            'stock': 6,
            'featured': False,
        },
        # Clothes
        {
            'name': 'Classic Double-Collar Indigo Denim',
            'slug': 'classic-indigo-shirt',
            'description': 'Smart denim button-down long-sleeve clothing item featuring durable structural seams, premium metal rivets, and indigo blue navy matching buttons. Combines classic denim aesthetics with absolute comfort.',
            'price': 98.00,
            'category': 'clothes',
            'brand': 'AURA APPAREL',
            'image': 'products/classic-indigo-shirt.png',
            'tryon_image': 'tryon/classic-indigo-shirt.png',
            'tryon_type': 'clothes',
            'stock': 20,
            'featured': True,
        },
        {
            'name': 'Stonewashed Charcoal Denim Shirt',
            'slug': 'stonewash-denim-shirt',
            'description': 'Durable long-sleeve utility shirt in a washed charcoal black shade. Features double breast pockets, durable metal snaps, and classic tailored cuff adjustments.',
            'price': 115.00,
            'category': 'clothes',
            'brand': 'AURA APPAREL',
            'image': 'products/classic-indigo-shirt.png',
            'tryon_image': 'tryon/classic-indigo-shirt.png',
            'tryon_type': 'clothes',
            'stock': 12,
            'featured': False,
        }
    ]

    products_objs = {}
    for prod in products_data:
        # Delete old product if it exists to refresh the images safely
        Product.objects.filter(slug=prod['slug']).delete()
        
        obj = Product.objects.create(
            name=prod['name'],
            slug=prod['slug'],
            description=prod['description'],
            price=prod['price'],
            category=categories_objs[prod['category']],
            brand=prod['brand'],
            image=prod['image'],
            tryon_image=prod['tryon_image'],
            tryon_type=prod['tryon_type'],
            stock=prod['stock'],
            featured=prod['featured']
        )
        products_objs[prod['slug']] = obj
        print(f"  + Re-created Product: {prod['name']}")

    # 7. Seed Reviews
    print("\n[INFO] Injecting mock customer review posts...")
    reviews_data = [
        {
            'user': admin_user,
            'product': products_objs['retro-aviator-blue'],
            'rating': 5,
            'comment': "Incredibly photorealistic sunglasses! The blue tint glass looks exactly like Lenskart luxe collections. The 3D drag fitting matches perfectly on the model selfie.",
        },
        {
            'user': admin_user,
            'product': products_objs['crimson-fedora-hat'],
            'rating': 5,
            'comment': "The wool texture on the slate gray fedora is incredibly detailed, and the red band gives it a fantastic branding look. Premium quality!",
        },
        {
            'user': admin_user,
            'product': products_objs['emerald-pendant-necklace'],
            'rating': 5,
            'comment': "Exceptional jewelry mockup. The gold chain links and the emerald reflection are extremely sharp. Perfect try-on positioning.",
        }
    ]

    for rev in reviews_data:
        Review.objects.create(
            user=rev['user'],
            product=rev['product'],
            rating=rev['rating'],
            comment=rev['comment']
        )
        print(f"  + Added review on {rev['product'].name} by {rev['user'].username}")
            
    print("\n==========================================================================")
    print("Database seeding completed! Photorealistic visual assets are fully primed.")
    print("==========================================================================")

if __name__ == '__main__':
    seed_database()

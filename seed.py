import pymysql
import random
import datetime
from tqdm import tqdm

DB_SETTINGS = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "admin",
    "database": "ecommerce_intelligence",
    "autocommit": False
}

# Predefined categories & products
CATEGORIES = [
    ("Electronics", "Tech"),
    ("Apparel", "Fashion"),
    ("Home & Kitchen", "Home"),
    ("Sports & Outdoors", "Leisure"),
    ("Beauty & Personal Care", "Cosmetics"),
    ("Automotive", "Garage"),
    ("Books", "Education"),
    ("Groceries", "Food"),
    ("Toys & Games", "Kids"),
    ("Jewelry", "Accessories")
]

PRODUCT_TEMPLATES = {
    "Electronics": ["Smartphone Pro", "Wireless Earbuds", "Smartwatch Elite", "4K Ultra Monitor", "Noise Cancelling Headphones", "Bluetooth Keyboard", "Ergonomic Wireless Mouse", "USB-C Hub Multiport", "1080p Web Camera", "Smart Speaker Assistant", "Mechanical Gaming Keyboard", "Portable External SSD", "LED Desk Lamp USB", "VR Headset Premium", "Wi-Fi 6 Router", "Action Camera 4K", "Fitness Tracker Band", "Graphics Drawing Tablet", "Wireless Charger Stand", "Dual Monitor Stand", "Charger Cable 3ft", "Protective Device Case"],
    "Apparel": ["Classic Denim Jacket", "Slim Fit Chino Pants", "Crewneck Cotton T-Shirt", "V-Neck Cashmere Sweater", "Running Athletics Shoes", "Leather Dress Shoes", "Winter Puffer Coat", "Athletic Training Shorts", "Polarized Sunglasses", "Canvas Casual Backpack", "Suede Winter Gloves", "Wool Knit Beanie", "Silk Neck Tie", "Premium Leather Belt", "Activewear Leggings", "Summer Sundress", "Smart Casual Blazer", "Rain Resistant Windbreaker", "Cozy Flannel Shirt", "Comfort Slippers"],
    "Home & Kitchen": ["Air Fryer XL", "Drip Coffee Maker", "High-Speed Blender", "Non-Stick Cookware Set", "Robot Vacuum Cleaner", "Memory Foam Pillow", "Egyptian Cotton Sheets", "Stainless Steel Kettle", "Chef Knife Set 8-inch", "Insulated Water Bottle", "Ceramic Dinnerware Set", "Cordless Handheld Vacuum", "Digital Food Scale", "Silicone Baking Mats", "Spice Rack Organizer", "Aromatherapy Diffuser", "Luxury Bath Towels", "Adjustable Standing Desk", "Ergonomic Office Chair", "Blackout Window Curtains"],
    "Sports & Outdoors": ["Hydro Vacuum Flask", "Resistance Bands Set", "Yoga Mat Non-Slip", "Adjustable Dumbbells Set", "Sleeping Bag Cold Weather", "Two-Person Camping Tent", "Carbon Fiber Trekking Poles", "LED Headlamp Waterproof", "Hydration Backpack", "Mountain Trail Bike", "Portable Hammock Double", "Disc Golf Starter Set", "Pickleball Paddle Set", "Inflatable Stand Up Paddleboard", "Swim Goggles Anti-Fog", "Ski & Snowboard Goggles", "Tennis Racket Pro", "Golf Balls 12-Pack", "Protective Bike Helmet", "Compass Navigation Tool"],
    "Beauty & Personal Care": ["Sonic Electric Toothbrush", "Hair Dryer Blow Dryer", "Facial Cleansing Brush", "Moisturizing Cream Hyaluronic", "Vitamin C Face Serum", "Organic Beard Oil", "Mineral Sunscreen SPF 50", "Charcoal Face Mask", "Matte Liquid Lipstick", "Waterproof Volumizing Mascara", "Professional Makeup Brush Set", "Natural Deodorant Aluminum-Free", "Essential Oils Gift Set", "Tea Tree Shampoo & Conditioner", "Hydrating Lip Balm Pack", "Exfoliating Body Scrub", "Self-Tanning Lotion", "Manicure Pedicure Kit", "Eucalyptus Bubble Bath", "Hand Cream Shea Butter"],
    "Automotive": ["Digital Tire Pressure Gauge", "Car Dash Camera 1080p", "Portable Car Jump Starter", "Heavy Duty Floor Mats", "Microfiber Cleaning Cloths", "Car Windshield Sun Shade", "OBD2 Bluetooth Scanner", "Leather Steering Wheel Cover", "Car Phone Mount Holder", "Trunk Cargo Organizer", "Car Wash Soap & Wax", "Scratch Repair Polish Kit", "Windshield Wiper Blades Set", "Jumper Cables Heavy Duty", "Emergency Roadside Kit", "Seat Back Organizer Pack", "Car Air Freshener Gel", "Dual Port USB Car Charger", "Wheel Brush Cleaning Tool", "Engine Air Filter"],
    "Books": ["The Tech Revolution", "Data Science Foundations", "Mystery of the Blue Chamber", "Journey through the Stars", "Mastering Advanced SQL", "Healthy Eating Guidebook", "History of Modern Civilizations", "Financial Freedom Playbook", "Creative Writing Exercises", "The Mindful Life Book", "Python Deep Dive", "World Geography Atlas", "Classic Poetry Anthology", "The Innovator's Journal", "Introduction to Macroeconomics", "Biographies of Great Leaders", "Self-Discipline Habits", "Fictional Tales of Adventure", "Mastering Negotiations", "Learning French Fast"],
    "Groceries": ["Organic Ground Coffee", "Pure Maple Syrup Grade A", "Extra Virgin Olive Oil", "Organic Raw Honey", "Himalayan Pink Salt", "Assorted Herbal Teas", "Gluten-Free Oats Pack", "Raw Almonds Unsalted", "Organic Quinoa Grain", "Dark Chocolate Bars 85%", "Whole Wheat Pasta", "Tomato Basil Pasta Sauce", "Natural Peanut Butter", "Organic Chia Seeds", "Snack Bar Energy Mix", "Apple Cider Vinegar", "Green Olives Jar", "Matcha Green Tea Powder", "Coconut Water Pack", "Roasted Cashews salted"],
    "Toys & Games": ["Classic Wooden Building Blocks", "Strategy Board Game Cosmos", "Remote Control Racing Car", "Premium Art Craft Kit", "Magnetic Building Tiles Set", "Plush Soft Teddy Bear", "Educational Solar Robot Kit", "Science Lab Volcano Kit", "Miniature Drone with Camera", "Kids Walkie Talkies Pair", "Card Game Party Fun", "Memory Match Board Game", "Jigsaw Puzzle 1000 Pieces", "Baby Sensory Activity Toy", "Outdoor Bubbles Machine", "Dinosaur Action Figures Set", "Musical Xylophone Toy", "Modeling Clay Play Kit", "Water Balloon Launcher", "Classic Chess & Checkers Set"],
    "Jewelry": ["Sterling Silver Hoop Earrings", "Classic Gold Plated Pendant", "Leather Wrap Unisex Bracelet", "Minimalist Silver Ring", "Pearl Stud Earrings Pair", "Titanium Mens Wedding Band", "Diamond Accent Tennis Bracelet", "Birthstone Charm Pendant", "Rose Gold Chain Necklace", "Stainless Steel Link Wristwatch", "Vintage Style Brooch Pin", "Bohemian Beaded Necklace", "Magnetic Therapy Bracelet", "Cubic Zirconia Engagement Ring", "Jewelry Travel Organizer Case", "Engraved Keepsake Locket", "Silver Anklet Double Chain", "Mens Carbon Fiber Cufflinks", "Crystal Drop Evening Earrings", "Velvet Jewelry Box Case"]
}

CITIES_STATES = [
    ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"), ("Houston", "TX"), 
    ("Phoenix", "AZ"), ("Philadelphia", "PA"), ("San Antonio", "TX"), ("San Diego", "CA"), 
    ("Dallas", "TX"), ("San Jose", "CA"), ("Austin", "TX"), ("Jacksonville", "FL"), 
    ("San Francisco", "CA"), ("Indianapolis", "IN"), ("Columbus", "OH"), ("Fort Worth", "TX"), 
    ("Charlotte", "NC"), ("Seattle", "WA"), ("Denver", "CO"), ("El Paso", "TX")
]

FIRST_NAMES = ["James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
               "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
               "Kenneth", "Kevin", "Brian", "George", "Edward", "Ronald", "Timothy", "Jason", "Jeffrey", "Ryan",
               "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
               "Lisa", "Nancy", "Betty", "Sandra", "Margaret", "Ashley", "Kimberly", "Emily", "Donna", "Michelle",
               "Dorothy", "Carol", "Amanda", "Melissa", "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia"]

LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
              "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
              "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
              "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
              "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts"]

COUPONS = [
    ("SAVE10", "Percentage", 10.0),
    ("WELCOME20", "Percentage", 20.0),
    ("HOLIDAY15", "Percentage", 15.0),
    ("BOGO50", "Percentage", 50.0),
    ("FASTSHIP", "Fixed", 199.00),
    ("VIP50", "Fixed", 1000.00),
    ("SUMMER10", "Percentage", 10.0),
    ("WINTER25", "Percentage", 25.0)
]

def generate_static_data(conn):
    cursor = conn.cursor()
    
    # 1. Insert Categories
    print("Inserting categories...")
    category_ids = {}
    for cat_name, dept in CATEGORIES:
        cursor.execute("INSERT INTO categories (category_name, department) VALUES (%s, %s)", (cat_name, dept))
        category_ids[cat_name] = cursor.lastrowid
        
    # 2. Insert Products
    print("Inserting products...")
    product_ids = []
    product_price_map = {}
    for cat_name, templates in PRODUCT_TEMPLATES.items():
        cat_id = category_ids[cat_name]
        for idx, p_name in enumerate(templates):
            price = round(random.uniform(199.00, 1999.00) if "Charger" in p_name or "Cable" in p_name or "Case" in p_name or "Filter" in p_name or "Freshener" in p_name or "Cream" in p_name or "Olives" in p_name or "Chocolate" in p_name or "Compass" in p_name or "Book" in p_name or "Tales" in p_name or "Ring" in p_name else random.uniform(2999.00, 79999.00), 2)
            cost = round(price * random.uniform(0.4, 0.7), 2)
            stock = random.randint(100, 2000)
            cursor.execute(
                "INSERT INTO products (product_name, category_id, price, cost, stock_quantity) VALUES (%s, %s, %s, %s, %s)",
                (p_name, cat_id, price, cost, stock)
            )
            p_id = cursor.lastrowid
            product_ids.append(p_id)
            product_price_map[p_id] = price
            
    # 3. Insert Coupons
    print("Inserting coupons...")
    coupon_ids = []
    for code, dtype, val in COUPONS:
        cursor.execute(
            "INSERT INTO coupons (coupon_code, discount_type, discount_value, start_date, end_date) VALUES (%s, %s, %s, %s, %s)",
            (code, dtype, val, '2023-01-01', '2026-12-31')
        )
        coupon_ids.append(cursor.lastrowid)
        
    # 4. Insert Customers
    print("Generating 40,000 customers...")
    customers_data = []
    start_date = datetime.date(2023, 1, 1)
    
    # Generate unique emails
    used_emails = set()
    for i in range(40000):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email = f"{first.lower()}.{last.lower()}.{i}@example.com"
        phone = f"+1-{random.randint(200,999)}-{random.randint(200,999)}-{random.randint(1000,9999)}"
        signup = start_date + datetime.timedelta(days=random.randint(0, 1200))
        city, state = random.choice(CITIES_STATES)
        country = "United States"
        segment = random.choice(["Standard", "Standard", "Standard", "Loyal", "VIP", "At Risk"])
        
        customers_data.append((first, last, email, phone, signup, city, state, country, segment))
        
    # Batch insert customers
    batch_size = 10000
    for j in range(0, len(customers_data), batch_size):
        chunk = customers_data[j:j+batch_size]
        cursor.executemany(
            "INSERT INTO customers (first_name, last_name, email, phone, sign_up_date, city, state, country, segment) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            chunk
        )
    conn.commit()
    print("Static data seeded successfully!")
    return product_ids, product_price_map, coupon_ids

def generate_orders_batch(conn, product_ids, product_price_map, coupon_ids, start_order_id=1, total_orders=1000000):
    cursor = conn.cursor()
    print(f"Generating {total_orders} orders and related payments, shipping, reviews, and returns...")
    
    # Get all customers and their signup dates
    cursor.execute("SELECT customer_id, sign_up_date FROM customers")
    customers = cursor.fetchall()  # List of tuples (customer_id, signup_date)
    num_customers = len(customers)
    
    # Create product lists by category to simulate product affinity
    # Let's say products 1-22 are Electronics (first category inserted)
    # We will fetch electronics ids
    cursor.execute("SELECT product_id FROM products p JOIN categories c ON p.category_id = c.category_id WHERE c.category_name = 'Electronics'")
    electronics_ids = [row[0] for row in cursor.fetchall()]
    charger_id = electronics_ids[-2] if len(electronics_ids) > 1 else product_ids[0]
    case_id = electronics_ids[-1] if len(electronics_ids) > 1 else product_ids[1]

    # Pre-generate dates
    base_start_date = datetime.datetime(2023, 1, 1)
    end_date = datetime.datetime(2026, 6, 30)
    total_days = (end_date - base_start_date).days
    
    # Batch settings
    batch_size = 20000
    
    # Prepare placeholders
    order_id_counter = start_order_id
    
    # Create a simple progress bar
    pbar = tqdm(total=total_orders)
    
    orders_batch = []
    items_batch = []
    payments_batch = []
    shipping_batch = []
    returns_batch = []
    reviews_batch = []
    
    for i in range(total_orders):
        # Pick a random customer and their signup date
        cust_id, signup_date = random.choice(customers)
        if isinstance(signup_date, str):
            signup_date = datetime.datetime.strptime(signup_date, "%Y-%m-%d").date()
        
        # Calculate valid order date (must be after signup date)
        signup_dt = datetime.datetime.combine(signup_date, datetime.time.min)
        days_after_signup = (end_date - signup_dt).days
        if days_after_signup <= 0:
            order_dt = signup_dt
        else:
            # Simulate seasonality
            while True:
                candidate_days = random.randint(0, days_after_signup)
                order_dt = signup_dt + datetime.timedelta(days=candidate_days, hours=random.randint(0,23), minutes=random.randint(0,59))
                
                # Seasonality weights:
                # Nov/Dec get 2x orders
                month = order_dt.month
                weekday = order_dt.weekday() # 0-6
                
                weight = 1.0
                if month in [11, 12]:
                    weight *= 2.0
                if weekday in [4, 5, 6]: # Fri, Sat, Sun
                    weight *= 1.3
                    
                if random.random() < (weight / 2.6):
                    break
        
        # Coupon selection (15% chance to use)
        coupon_id = None
        coupon_code = None
        coupon_disc_type = None
        coupon_disc_val = 0.00
        if random.random() < 0.15:
            coupon_id = random.choice(coupon_ids)
            # Retrieve coupon metadata (we can simulate or look up, let's hardcode based on index)
            # Coupons index: SAVE10 (0), WELCOME20 (1), HOLIDAY15 (2), BOGO50 (3), FASTSHIP (4), VIP50 (5), SUMMER10 (6), WINTER25 (7)
            # Let's map it based on ID offset
            c_idx = (coupon_id - coupon_ids[0]) % len(COUPONS)
            coupon_code, coupon_disc_type, coupon_disc_val = COUPONS[c_idx]
            
        # Select Order items (1-3 items)
        num_items = random.choices([1, 2, 3], weights=[0.70, 0.20, 0.10])[0]
        selected_products = []
        
        # Simulating Product Affinity
        first_product = random.choice(product_ids)
        selected_products.append(first_product)
        
        if num_items > 1:
            # Affinity rule: if first is electronics, add charger/case with high probability
            if first_product in electronics_ids and random.random() < 0.4:
                selected_products.append(random.choice([charger_id, case_id]))
            else:
                selected_products.append(random.choice(product_ids))
        if num_items > 2:
            selected_products.append(random.choice(product_ids))
            
        # Remove duplicate product selections in same order to maintain valid structure
        selected_products = list(set(selected_products))
        
        # Calculate costs
        items_cost = 0.00
        order_items_temp = []
        for p_id in selected_products:
            qty = random.choices([1, 2, 3, 5], weights=[0.85, 0.10, 0.04, 0.01])[0]
            unit_price = product_price_map[p_id]
            
            # Apply coupon discount
            item_discount = 0.00
            if coupon_id:
                if coupon_disc_type == 'Percentage':
                    item_discount = round((unit_price * qty) * (coupon_disc_val / 100.0), 2)
                else:
                    item_discount = round(min(coupon_disc_val / num_items, unit_price * qty), 2)
                    
            items_cost += (unit_price * qty) - item_discount
            order_items_temp.append((order_id_counter, p_id, qty, unit_price, item_discount))
            
        # Shipping Costs & Method
        shipping_method = random.choices(["Standard", "Express", "Overnight", "Free"], weights=[0.50, 0.20, 0.05, 0.25])[0]
        shipping_cost = 0.00
        if shipping_method == "Standard":
            shipping_cost = 99.00
        elif shipping_method == "Express":
            shipping_cost = 249.00
        elif shipping_method == "Overnight":
            shipping_cost = 499.00
            
        if items_cost > 3999.00:
            shipping_method = "Free"
            shipping_cost = 0.00
            
        total_amount = round(items_cost + shipping_cost, 2)
        
        # Status
        status = random.choices(["Completed", "Pending", "Cancelled", "Refunded"], weights=[0.90, 0.03, 0.04, 0.03])[0]
        
        orders_batch.append((order_id_counter, cust_id, order_dt, total_amount, coupon_id, status))
        items_batch.extend(order_items_temp)
        
        # Payment details
        pay_method = random.choices(["Credit Card", "PayPal", "Debit Card", "UPI"], weights=[0.45, 0.25, 0.15, 0.15])[0]
        pay_status = "Success"
        if status == "Cancelled":
            pay_status = "Failed"
        elif status == "Refunded":
            pay_status = "Refunded"
        payments_batch.append((order_id_counter, order_dt + datetime.timedelta(minutes=random.randint(1,15)), pay_method, pay_status, total_amount))
        
        # Shipping details
        ship_status = "Delivered"
        if status == "Pending":
            ship_status = "In Transit"
        elif status == "Cancelled":
            ship_status = "Shipped"
        elif status == "Refunded":
            ship_status = "Delivered"
            
        carrier = random.choice(["FedEx", "UPS", "USPS", "DHL"])
        tracking = f"1Z{random.randint(1000000000000000, 9999999999999999)}"
        ship_date = order_dt + datetime.timedelta(hours=random.randint(8, 48))
        deliv_date = ship_date + datetime.timedelta(days=random.randint(1, 5)) if ship_status == "Delivered" else None
        shipping_batch.append((order_id_counter, shipping_method, shipping_cost, ship_status, carrier, tracking, ship_date, deliv_date))
        
        # Returns (Approved return if order was Refunded, or 1% chance for Completed orders)
        is_returned = (status == "Refunded") or (status == "Completed" and random.random() < 0.01)
        if is_returned:
            ret_p_id = random.choice(selected_products)
            ret_reason = random.choice(["Defective", "Doesn't Fit", "Changed Mind", "Late Delivery", "Wrong Item"])
            # Find matching item price
            ret_refund = 0.00
            for o_id, p_id, q, u_p, disc in order_items_temp:
                if p_id == ret_p_id:
                    ret_refund = (u_p * q) - disc
                    break
            ret_date = order_dt + datetime.timedelta(days=random.randint(2, 20))
            ret_status = "Approved" if status == "Refunded" else random.choice(["Approved", "Rejected", "Pending"])
            returns_batch.append((order_id_counter, ret_p_id, ret_date, ret_reason, ret_refund, ret_status))
            
            # Auto-align order/payment status if completed order return got approved
            if status == "Completed" and ret_status == "Approved":
                # Modify back-inserted orders status (slice and change)
                orders_batch[-1] = (order_id_counter, cust_id, order_dt, total_amount, coupon_id, "Refunded")
                payments_batch[-1] = (order_id_counter, payments_batch[-1][1], pay_method, "Refunded", total_amount)
                
        # Reviews (30% chance for completed/refunded orders)
        if status in ["Completed", "Refunded"] and random.random() < 0.30:
            rev_p_id = random.choice(selected_products)
            # Correlate review rating with returns
            if is_returned and rev_p_id == ret_p_id:
                rating = random.choice([1, 2])
                rev_text = random.choice(["Terrible product, broke immediately.", "Did not fit well, had to return.", "Disappointed with quality.", "Late delivery and incorrect item specifications."])
            else:
                rating = random.choices([5, 4, 3, 2, 1], weights=[0.55, 0.25, 0.12, 0.05, 0.03])[0]
                rev_text = random.choice(["Excellent purchase, works perfectly!", "Great value for the price, highly recommended.", "Good product, does the job.", "Decent quality, but shipping was a bit slow.", "Satisfied with this buy."])
            
            rev_date = order_dt + datetime.timedelta(days=random.randint(1, 10))
            reviews_batch.append((cust_id, rev_p_id, order_id_counter, rating, rev_text, rev_date))
            
        order_id_counter += 1
        
        # Flush to database in batches
        if len(orders_batch) >= batch_size:
            cursor.executemany(
                "INSERT INTO orders (order_id, customer_id, order_date, total_amount, coupon_id, status) VALUES (%s, %s, %s, %s, %s, %s)",
                orders_batch
            )
            cursor.executemany(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_amount) VALUES (%s, %s, %s, %s, %s)",
                items_batch
            )
            cursor.executemany(
                "INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount) VALUES (%s, %s, %s, %s, %s)",
                payments_batch
            )
            cursor.executemany(
                "INSERT INTO shipping (order_id, shipping_method, shipping_cost, status, carrier, tracking_number, ship_date, delivery_date) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                shipping_batch
            )
            
            if returns_batch:
                cursor.executemany(
                    "INSERT INTO returns (order_id, product_id, return_date, return_reason, refund_amount, status) VALUES (%s, %s, %s, %s, %s, %s)",
                    returns_batch
                )
            if reviews_batch:
                cursor.executemany(
                    "INSERT INTO reviews (customer_id, product_id, order_id, rating, review_text, review_date) VALUES (%s, %s, %s, %s, %s, %s)",
                    reviews_batch
                )
                
            conn.commit()
            pbar.update(len(orders_batch))
            
            # Reset batches
            orders_batch = []
            items_batch = []
            payments_batch = []
            shipping_batch = []
            returns_batch = []
            reviews_batch = []
            
    # Flush remaining
    if orders_batch:
        cursor.executemany(
            "INSERT INTO orders (order_id, customer_id, order_date, total_amount, coupon_id, status) VALUES (%s, %s, %s, %s, %s, %s)",
            orders_batch
        )
        cursor.executemany(
            "INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_amount) VALUES (%s, %s, %s, %s, %s)",
            items_batch
        )
        cursor.executemany(
            "INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount) VALUES (%s, %s, %s, %s, %s)",
            payments_batch
        )
        cursor.executemany(
            "INSERT INTO shipping (order_id, shipping_method, shipping_cost, status, carrier, tracking_number, ship_date, delivery_date) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            shipping_batch
        )
        
        if returns_batch:
            cursor.executemany(
                "INSERT INTO returns (order_id, product_id, return_date, return_reason, refund_amount, status) VALUES (%s, %s, %s, %s, %s, %s)",
                returns_batch
            )
        if reviews_batch:
            cursor.executemany(
                "INSERT INTO reviews (customer_id, product_id, order_id, rating, review_text, review_date) VALUES (%s, %s, %s, %s, %s, %s)",
                reviews_batch
            )
            
        conn.commit()
        pbar.update(len(orders_batch))
        
    pbar.close()
    print("Orders data seeded successfully!")

def main():
    conn = pymysql.connect(**DB_SETTINGS)
    try:
        # Disable foreign key checks to make inserts even faster
        cursor = conn.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("SET UNIQUE_CHECKS = 0")
        cursor.execute("SET SQL_LOG_BIN = 0") # Speeds up local DB logs if enabled
        conn.commit()
        
        # Generate static tables
        product_ids, product_price_map, coupon_ids = generate_static_data(conn)
        
        # Generate dynamic order tables
        generate_orders_batch(conn, product_ids, product_price_map, coupon_ids, total_orders=50000)
        
    except Exception as e:
        conn.rollback()
        print("An error occurred during seeding:")
        import traceback
        traceback.print_exc()
    finally:
        cursor = conn.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        cursor.execute("SET UNIQUE_CHECKS = 1")
        cursor.execute("SET SQL_LOG_BIN = 1")
        conn.commit()
        conn.close()

if __name__ == "__main__":
    main()

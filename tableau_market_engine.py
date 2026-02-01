import requests, sqlite3, csv
from datetime import datetime

class TableauMasterEngine:
    def __init__(self):
        self.db_name = "tableau_master.db"
        self._init_db()

    def _init_db(self):
        """Creates the local SQL warehouse for persistent storage."""
        with sqlite3.connect(self.db_name) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS market_data (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name TEXT, price REAL, mkt_cap REAL, 
                            change_24h REAL, vol_24h REAL, timestamp TEXT)''')

    def sync_data(self):
        """Performs a Remote API Handshake to fetch live market metrics."""
        print("\n🛰️  Syncing Global Market Intelligence...")
        url = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=50&price_change_percentage=24h"
        try:
            data = requests.get(url).json()
            with sqlite3.connect(self.db_name) as conn:
                records = [(x['name'], x['current_price'], x['market_cap'], 
                            x['price_change_percentage_24h'], x['total_volume'], datetime.now().ctime()) for x in data]
                conn.execute("DELETE FROM market_data")
                conn.executemany("INSERT INTO market_data (name, price, mkt_cap, change_24h, vol_24h, timestamp) VALUES (?,?,?,?,?,?)", records)
            print("✅ Database Refreshed with latest market data.")
        except Exception:
            print("❌ Sync Error: Unable to reach the API. Please check your connection.")

    def show_menu_options(self):
        """Displays the Dual-Language Professional Interface."""
        print("\n" + "=" * 75)
        print("                MAIN MENU: MARKET INTELLIGENCE ENGINE")
        print("=" * 75)
        print("[📊 MARKET VISUALS]")
        print("1.  Market Cap Hierarchy (Visual Bar Chart: See which coins are the biggest)")
        print("2.  Asset Spot-Search (Direct Search: Find price and rank for a specific coin)")
        print("3.  Daily Volatility Leaders (Market Movers: See today's winners and losers)")
        
        print("\n[🧠 ADVANCED ANALYTICS]")
        print("4.  Price Tier Filtration (Budget Filter: Find coins that fit your price range)")
        print("5.  Liquidity/Whale Alert (Volume Tracker: Find where big money is moving)")
        
        print("\n[⚙️ SYSTEM OPERATIONS]")
        print("6.  Data Persistence Export (Save File: Download all market data into a CSV)")
        print("7.  Remote API Handshake (Update Now: Connect for latest prices)")
        print("8.  Terminate Session (Exit: Safely close the program)")
        print("-" * 75)

    def run_interface(self):
        """Main interaction loop for the intelligence engine."""
        print("\n" + "⭐" * 40)
        print("   TABLEAU-STYLE ANALYTICS PLATFORM")
        print("⭐" * 40)
        
        self.show_menu_options()

        while True:
            choice = input("\nEnter Action (1-8) or type 'menu': ").lower()
            
            if choice == '8' or choice == 'exit':
                print("Terminating Session. Goodbye!")
                break
            
            if choice == 'menu':
                self.show_menu_options()
                continue

            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                
                # 1. Visual Hierarchy
                if choice == '1':
                    cursor.execute("SELECT name, mkt_cap FROM market_data LIMIT 10")
                    rows = cursor.fetchall()
                    if rows:
                        max_v = rows[0][1]
                        print("\n--- MARKET CAP HIERARCHY (Top 10) ---")
                        for n, v in rows:
                            bar = '█' * int((v/max_v)*20)
                            print(f"{n.ljust(15)} | {bar} ${v/1e9:.1f}B")
                    else: print("❌ Warehouse empty. Sync data first (Option 7).")

                # 2. Spot Search
                elif choice == '2':
                    name = input("Enter Asset Name: ").capitalize()
                    cursor.execute("SELECT * FROM market_data WHERE name LIKE ?", (f'%{name}%',))
                    r = cursor.fetchone()
                    if r: print(f"\n✅ {r[1]} | Price: ${r[2]:,.2f} | 24h Change: {r[4]:.2f}%")
                    else: print("❌ Asset not found.")

                # 3. Volatility
                elif choice == '3':
                    for label, order in [("🚀 TOP GAINERS", "DESC"), ("📉 TOP LOSERS", "ASC")]:
                        cursor.execute(f"SELECT name, change_24h FROM market_data ORDER BY change_24h {order} LIMIT 3")
                        print(f"\n{label}:")
                        for r in cursor.fetchall(): print(f"  {r[0]}: {r[1]:.2f}%")

                # 4. Filtration
                elif choice == '4':
                    try:
                        l, h = float(input("Min $: ")), float(input("Max $: "))
                        cursor.execute("SELECT name, price FROM market_data WHERE price BETWEEN ? AND ?", (l, h))
                        print(f"\n--- ASSETS IN ${l} TO ${h} RANGE ---")
                        for r in cursor.fetchall(): print(f"💎 {r[0]}: ${r[1]:,.2f}")
                    except ValueError: print("❌ Please enter numbers.")

                # 5. Whale Activity
                elif choice == '5':
                    cursor.execute("SELECT name, (vol_24h/mkt_cap) FROM market_data WHERE vol_24h > (mkt_cap * 0.1)")
                    print("\n🐳 ANALYZING INSTITUTIONAL FLOW (Whale Activity):")
                    res = cursor.fetchall()
                    if res:
                        for n, r in res: print(f"✔️ {n.ljust(15)} | Activity Ratio: {r:.2f}")
                    else: print("Market is stable. No high-volume activity.")

                # 6. CSV Export
                elif choice == '6':
                    cursor.execute("SELECT * FROM market_data")
                    with open('market_export.csv', 'w', newline='') as f:
                        writer = csv.writer(f)
                        writer.writerow(['ID', 'Name', 'Price', 'Market Cap', '24h Change', 'Volume', 'Timestamp'])
                        writer.writerows(cursor.fetchall())
                    print("📂 Data saved to 'market_export.csv'.")

                # 7. Sync
                elif choice == '7':
                    self.sync_data()

                print("\n" + "-"*40)
                nav = input("Task Complete. Show Menu again? (y/n): ").lower()
                if nav == 'y': self.show_menu_options()

if __name__ == "__main__":
    app = TableauMasterEngine()
    app.sync_data()
    app.run_interface()
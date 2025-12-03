import pandas as pd

class CarRecommender:
    
    # load dataset
    def load_cars(self, csv_file_path):
        print("Loading Car Dataset...\n")        
        df = pd.read_csv(csv_file_path, encoding="ISO-8859-1")
        self.df = df
        print(df.head())
    
    # get user preferences
    def add_preferences(self):
        print("\nCar Research Assistant\n")
        
        self.pref_brand = input("Preferred Brand (e.g., Toyota, Tesla, ANY): ")
        self.pref_fuel = input("Preferred Fuel Type (Gasoline, Electric, Hybrid, ANY): ")
        self.pref_body = input("Preferred Body Type (SUV, Sedan, ANY): ")
        self.pref_min_budget = float(input("Minimum Budget ($): "))
        self.pref_max_budget = float(input("Maximum Budget ($): "))
    
    # recommend cars based on preferences
    def recommend_cars(self):
        print("\nCar Recommendations Based on Your Preferences\n")
        
        df = self.df.copy()
        
        # Filter by brand
        if self.pref_brand.lower() != "any":
            df = df[df['Brand'].str.contains(self.pref_brand, case=False)]
        
        # Filter by fuel type
        if self.pref_fuel.lower() != "any":
            df = df[df['Fuel_Type'].str.contains(self.pref_fuel, case=False)]
        
        # Filter by body type
        if self.pref_body.lower() != "any":
            df = df[df['Body_Type'].str.contains(self.pref_body, case=False)]
        
        # Filter by budget range
        # Doesn't validate input
        df = df[(df['Price'] >= self.pref_min_budget) & (df['Price'] <= self.pref_max_budget)]
        
        if df.empty:
            print("No cars found matching your preferences.")
        else:
            print(df[['Brand', 'Model', 'Year', 'Fuel_Type', 'Body_Type', 'Price']])

def main_menu():
    """Main entry point for car recommender"""
    agent = CarRecommender()
    print("NEW CAR RESEARCH & COMPARISON CHATBOT")

    csv_file_path = "modules/carDB.csv"
    agent.load_cars(csv_file_path)
    agent.add_preferences()
    agent.recommend_cars()

if __name__ == "__main__":
    main_menu()

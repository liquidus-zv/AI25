import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from sklearn.model_selection import train_test_split, KFold, cross_val_score, GroupKFold
from sklearn.neighbors import KNeighborsRegressor, NearestNeighbors
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

class mpgRegressor:
    
    # load mpg dataset
    def load_data(self, file_path):
        df = pd.read_csv(file_path)
        self.df = df
        
        print(df.head().to_string(index=True))
        print('\n Data Size = ', df.shape)
        print(df.describe())
        
    # 3d scatter plot of Horsepower and Weight vs. MPG
    # 
    def visualizeData_bef_modeling(self):   
        print('\n VISUALIZE DATA PATTERNS BEFORE MODELING')
                
        df = self.df
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        ax.scatter(df['Horsepower'], df['Weight'], df['MPG'], c='b', marker='o', alpha=0.5)
        ax.set_xlabel('Horsepower')
        ax.set_ylabel('Weight')
        ax.set_zlabel('MPG')
        ax.set_title('3D Scatter Plot: Horsepower, Weight vs. MPG')
        
        plt.show()
        
    # data preprocessing: feature scaling, train-test split
    def data_preprocessing(self):
        df = self.df
                
        # Define features and target
        features = df[['Cylinders', 'Displacement', 'Horsepower', 'Weight', 'Acceleration', 'Model_Year', 'Origin']]
        target = df['MPG']
        
        X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.1, random_state=1)
        
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)
        
        self.df = df
        self.scaler = scaler
        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test
    
    # performs group kfold cross-validation for different neighbors and weight values
    # this decided which n and weight used in train_agent_predict_test
    def kfold_knn_variants_group(self, knn_params_list=None, n_splits=5):
        # Default KNN configurations
        knn_params_list = [
            {"n_neighbors": 3, "weights": "distance"},
            {"n_neighbors": 5, "weights": "uniform"},
            {"n_neighbors": 7, "weights": "uniform"},
            {"n_neighbors": 5, "weights": "distance"}
        ]

        X = self.df[['Cylinders', 'Displacement', 'Horsepower', 'Weight', 'Acceleration', 'Model_Year', 'Origin']].values
        y = self.df['MPG'].values
        groups = self.df['Model_Year'].values  # Use Model_Year as groups to ensure cars from same year are in same fold

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        gkf = GroupKFold(n_splits=n_splits)

        results = {}  # Store MSE for each configuration

        for params in knn_params_list:
            label = f"k={params['n_neighbors']}, w={params['weights']}"
            results[label] = []

            for train_idx, test_idx in gkf.split(X_scaled, y, groups=groups):
                X_train, X_test = X_scaled[train_idx], X_scaled[test_idx]
                y_train, y_test = y[train_idx], y[test_idx]

                model = KNeighborsRegressor(**params)
                model.fit(X_train, y_train)
                preds = model.predict(X_test)
                mse = mean_squared_error(y_test, preds)
                results[label].append(mse)

        # Visualization
        plt.figure(figsize=(10, 6))
        for label, mse_list in results.items():
            plt.plot(range(1, n_splits+1), mse_list, marker='o', label=label)

        plt.xlabel("Fold")
        plt.ylabel("Mean Squared Error (MSE)")
        plt.title("Group K-Fold Cross-Validation: KNN Variants")
        plt.xticks(range(1, n_splits+1))
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.legend()
        plt.show()
        
        # Print mean MSE per configuration
        for label, mse_list in results.items():
            print(f"{label}: Mean MSE = {np.mean(mse_list):.4f}")
        
    # train the agent and predict on test set
    def train_agent_predict_test(self):   
        X_train, y_train, X_test = self.X_train, self.y_train, self.X_test
        
        kNN_learner = KNeighborsRegressor(n_neighbors=3, weights='distance')
        kNN_learner.fit(X_train, y_train)
                
        self.pred = kNN_learner.predict(X_test)                
        self.kNN_learner = kNN_learner
        
    # evaluate the agent's performance with r2 and mse, visualize predictions
    def evaluate_KNN_agent(self):     
        print('\n PERFORMANCE EVALUATIONS')
        y_test, pred_y = self.y_test, self.pred
        
        r2 = r2_score(y_test, pred_y)
        mse = mean_squared_error(y_test, pred_y)
        print("R-squared = ", round(r2, 4))
        print("MSE = ", round(mse, 4))                     
        
        # Visualize predictions        
        plt.figure(figsize=(8, 6))
        plt.scatter(y_test, pred_y, alpha=0.6, color='green', label='Predictions')
        plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', label='Perfect Fit Line')
        plt.xlabel("True MPG")
        plt.ylabel("Predicted MPG")
        plt.title("True vs Predicted Fuel Efficiency")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()

    # make prediction baseed on new input (percept)
    def predict_new_percept(self, cylinders, displacement, horsepower, weight, acceleration, model_year, origin): 
        
        new_input = pd.DataFrame([[cylinders, displacement, horsepower, weight, acceleration, model_year, origin]], 
                         columns=['Cylinders', 'Displacement', 'Horsepower', 'Weight', 'Acceleration', 'Model_Year', 'Origin'])
        
        # Scale and predict
        new_scaled = self.scaler.transform(new_input)
        new_pred = self.kNN_learner.predict(new_scaled)                    
        
        print('\n Predicted Fuel Efficiency (MPG) = ', round(new_pred[0], 2))
        
    def visualize_new_prediction_neighbors_2d(self, new_input):
        
        #Visualize the new car prediction relative to its k nearest neighbors in 2D (Horsepower vs Weight).
        # Scale features
        X_scaled = self.scaler.transform(self.df[['Cylinders', 'Displacement', 'Horsepower', 
                                                  'Weight', 'Acceleration', 'Model_Year', 'Origin']])
        new_scaled = self.scaler.transform(new_input)

        # Find k nearest neighbors
        k = self.kNN_learner.n_neighbors
        nbrs = NearestNeighbors(n_neighbors=k)
        nbrs.fit(X_scaled)
        distances, indices = nbrs.kneighbors(new_scaled)

        neighbors = self.df.iloc[indices[0]]

        # Plot
        plt.figure(figsize=(10, 6))

        # All cars colored by MPG
        sc = plt.scatter(self.df['Horsepower'], self.df['Weight'], c=self.df['MPG'], cmap='viridis', alpha=0.5)
        plt.colorbar(sc, label='MPG')

        # Neighbors in red
        plt.scatter(neighbors['Horsepower'], neighbors['Weight'], c='red', s=100, label=f'{k} Nearest Neighbors')

        # New car in black
        new_mpg = self.kNN_learner.predict(new_scaled)[0]
        plt.scatter(new_input['Horsepower'], new_input['Weight'], c='black', s=150, label=f'New Car (Pred MPG={new_mpg:.2f})', marker='X')

        plt.xlabel('Horsepower')
        plt.ylabel('Weight')
        plt.title('New Car vs Nearest Neighbors (2D)')
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.show()
        
#----------------------------Driver Code--------------------------------------    
def main_menu():
    """Main entry point for KNN Regressor"""
    agent = mpgRegressor()

    file_path = 'modules/auto_mpg.csv'
    agent.load_data(file_path)
    agent.visualizeData_bef_modeling()
    agent.data_preprocessing()
    agent.train_agent_predict_test()
    agent.kfold_knn_variants_group()
    agent.evaluate_KNN_agent()

    print('\nPREDICT NEW CAR')
    while True:       
        # Get user input
        cylinders = int(input("Enter number of cylinders: "))
        displacement = float(input("Enter engine displacement: "))
        horsepower = float(input("Enter horsepower: "))   
        weight = float(input("Enter weight (lbs): "))
        acceleration = float(input("Enter acceleration (0-60 mph): "))      
        model_year = int(input("Enter model year (e.g., 82): "))
        origin = int(input("Enter origin (1=USA, 2=Europe, 3=Japan): "))
        
        # Create DataFrame for new input
        new_car = pd.DataFrame([[cylinders, displacement, horsepower, weight, acceleration, model_year, origin]],
                               columns=['Cylinders', 'Displacement', 'Horsepower', 
                                        'Weight', 'Acceleration', 'Model_Year', 'Origin'])
        
        # Predict MPG
        agent.predict_new_percept(cylinders, displacement, horsepower, weight, acceleration, model_year, origin)   
        
        # Visualize new car vs neighbors
        agent.visualize_new_prediction_neighbors_2d(new_car)
        
        # Continue or quit
        n = input("\nPress Enter to continue or enter 'q' to Quit: ")
        if n.strip().lower() == 'q':
            break

if __name__ == "__main__":
    main_menu()
from sklearn.linear_model import LinearRegression
import pandas as pd

# Dummy model for demonstration
class SalesPredictor:
    def __init__(self):
        self.model = LinearRegression()

    def train(self, X, y):
        self.model.fit(X, y)

    def predict(self, X):
        return self.model.predict(X)

# Example usage
if __name__ == '__main__':
    df = pd.read_csv('../../data/superstore.csv')
    # Dummy: use Quantity to predict Sales
    X = df[['Quantity']]
    y = df['Sales']
    predictor = SalesPredictor()
    predictor.train(X, y)
    print('Predicted sales for Quantity=10:', predictor.predict([[10]])) 
import pandas as pd

def main():
    df = pd.read_csv('../../data/superstore.csv')
    print('Rows:', len(df))
    print('Columns:', list(df.columns))
    print('Sample:', df.head())

if __name__ == '__main__':
    main() 
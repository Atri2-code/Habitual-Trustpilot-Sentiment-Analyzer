import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def analyze_customer_feedback(input_csv, output_csv):
    """
    Reads customer reviews, analyzes sentiment, and flags actionable categories.
    """
    print("Initializing sentiment analyzer...")
    analyzer = SentimentIntensityAnalyzer()
    
    try:
        df = pd.read_csv(input_csv)
    except FileNotFoundError:
        print(f"Error: Could not find {input_csv}. Please ensure the file exists.")
        return

    if 'Review' not in df.columns:
        print("Error: CSV must contain a 'Review' column.")
        return

    # Analyze sentiment scores
    df['Sentiment_Score'] = df['Review'].apply(lambda x: analyzer.polarity_scores(str(x))['compound'])
    
    # Categorize business impact based on scores and keywords
    def categorize_feedback(row):
        review = str(row['Review']).lower()
        score = row['Sentiment_Score']
        
        if score <= -0.05:
            if any(word in review for word in ['cancel', 'refund', 'stop', 'quit', 'waste']):
                return 'High Churn Risk'
            return 'Negative UX / Friction'
        elif score >= 0.5:
            return 'Positive UX / Advocate'
        else:
            if any(word in review for word in ['add', 'wish', 'feature', 'could you', 'missing']):
                return 'Feature Request'
            return 'Neutral / General'

    df['Business_Category'] = df.apply(categorize_feedback, axis=1)
    
    # Save the processed data
    df.to_csv(output_csv, index=False)
    print(f"Analysis complete. Results saved to {output_csv}")
    
    # Generate an operational summary
    print("\n--- OPERATIONAL SUMMARY ---")
    print(df['Business_Category'].value_counts())
    print("---------------------------\n")

if __name__ == "__main__":
    # Ensure you have a dummy data file named raw_reviews.csv in the same folder
    analyze_customer_feedback('raw_reviews.csv', 'categorized_insights.csv')

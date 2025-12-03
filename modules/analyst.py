import time
from nltk import sent_tokenize
from nltk import word_tokenize
import matplotlib.pyplot as vis
from nltk.probability import FreqDist
from nltk.corpus import stopwords
import PyPDF2 as pp2
from wordcloud import WordCloud
from nltk.sentiment import SentimentIntensityAnalyzer


class Local_files_scraper: 
    def __init__(self):
        self.sia = SentimentIntensityAnalyzer()
        
    def accessData(self, location):         
        pdf_file = open(location, 'rb')
        read_pdf = pp2.PdfReader(pdf_file)
        pdf_numPages = len(read_pdf.pages)    
        
        self.pdf_numPages = pdf_numPages
        self.read_pdf = read_pdf
        return pdf_numPages

    def Sentence_tokenizer(self, pg):    
        pdf_page = self.read_pdf.pages[pg]
        text = pdf_page.extract_text()
        sentences = sent_tokenize(text)
        sentences = [w.replace('\n','').lower() for w in sentences]
        self.text = text
        self.sentences = sentences
        
    def Word_tokenizer(self):    
        all_words = word_tokenize(self.text)
        self.all_words = all_words   

    def getRid_meaningless_xters(self):
        words_minus_punct = []
        
        #Get rid of punctuations
        for wd in self.all_words:
            if wd.isalpha():
                words_minus_punct.append(wd.lower())
        
        #Get rid of conjuctions/stopwords
        words_minus_conjuctions = []
        conjuctions = stopwords.words("english")
        
        for wd in words_minus_punct:
            if wd not in conjuctions:
                words_minus_conjuctions.append(wd)
                              
        self.meaningful_words = words_minus_conjuctions      

    def Word_Distr_visualizer(self):  
        word_freq = FreqDist(self.meaningful_words)
        print('\n', word_freq.most_common(20))
                
        word_freq.plot(20)   
    
    def decode_message(self, pg):
        decision_keywords = WordCloud(width=800, height=600, background_color='white').generate(str(self.meaningful_words))
        vis.figure(figsize = (10,10))
        vis.title(f"WordCloud - Page {pg+1}")
        vis.axis("off")
        vis.imshow(decision_keywords)
        vis.show()
   
    def analyze_sentiment(self, pg):
        """Analyze sentiment for the current page"""
        # Analyze overall page sentiment
        page_sentiment = self.sia.polarity_scores(self.text)
        
        # Classify overall sentiment
        compound_score = page_sentiment['compound']
        if compound_score >= 0.05:
            sentiment_label = "POSITIVE"
        elif compound_score <= -0.05:
            sentiment_label = "NEGATIVE"
        else:
            sentiment_label = "NEUTRAL"
        
        # Quick progress indicator
        print(f"Page {pg+1:2d}: {sentiment_label:8s} (pos:{page_sentiment['pos']:.2f} neg:{page_sentiment['neg']:.2f} compound:{compound_score:.3f})")
        
        return page_sentiment
    
    def plot_sentiment_scores(self, sentiment_scores, pg):
        """Store sentiment data instead of plotting individual pages"""
        # Removed - will consolidate all visualizations at end
        pass
        
    def generate_sentiment_summary(self, all_sentiments):
        """Generate a summary of sentiment across all pages"""
        print(f"\n{'='*70}")
        print(f"SENTIMENT ANALYSIS SUMMARY - {len(all_sentiments)} Pages")
        print(f"{'='*70}")
        
        avg_positive = sum(s['pos'] for s in all_sentiments) / len(all_sentiments)
        avg_negative = sum(s['neg'] for s in all_sentiments) / len(all_sentiments)
        avg_neutral = sum(s['neu'] for s in all_sentiments) / len(all_sentiments)
        avg_compound = sum(s['compound'] for s in all_sentiments) / len(all_sentiments)
        
        print(f"\nOverall Document Scores:")
        print(f"  Positive: {avg_positive:.3f} | Negative: {avg_negative:.3f} | Neutral: {avg_neutral:.3f}")
        print(f"  Compound: {avg_compound:.3f}")
        
        # Overall classification
        if avg_compound >= 0.05:
            overall_sentiment = "POSITIVE"
        elif avg_compound <= -0.05:
            overall_sentiment = "NEGATIVE"
        else:
            overall_sentiment = "NEUTRAL"
            
        print(f"\n  Overall Sentiment: {overall_sentiment}")
        print(f"\nGenerating consolidated visualization dashboard...\n")
        
        # Plot overall sentiment trend
        self.plot_sentiment_trend(all_sentiments)
        
        return {
            'avg_positive': avg_positive,
            'avg_negative': avg_negative,
            'avg_neutral': avg_neutral,
            'avg_compound': avg_compound,
            'overall_sentiment': overall_sentiment
        }
    
    def plot_sentiment_trend(self, all_sentiments):
        """Create consolidated sentiment dashboard with subplots"""
        pages = list(range(1, len(all_sentiments) + 1))
        compound_scores = [s['compound'] for s in all_sentiments]
        positive_scores = [s['pos'] for s in all_sentiments]
        negative_scores = [s['neg'] for s in all_sentiments]
        
        # Create single figure with multiple subplots
        vis.figure(figsize=(14, 10))
        
        # Plot 1: Sentiment trend across pages
        ax1 = vis.subplot(2, 2, 1)
        ax1.plot(pages, compound_scores, marker='o', linewidth=2, markersize=6, color='steelblue')
        ax1.axhline(y=0.05, color='green', linestyle='--', alpha=0.5, label='Positive Threshold')
        ax1.axhline(y=-0.05, color='red', linestyle='--', alpha=0.5, label='Negative Threshold')
        ax1.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
        ax1.set_title('Sentiment Trend Across Pages', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Page Number')
        ax1.set_ylabel('Compound Score')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Plot 2: Average scores bar chart
        ax2 = vis.subplot(2, 2, 2)
        avg_pos = sum(positive_scores) / len(positive_scores)
        avg_neg = sum(negative_scores) / len(negative_scores)
        avg_neutral = sum(1 - p - n for p, n in zip(positive_scores, negative_scores)) / len(positive_scores)
        
        labels = ['Positive', 'Negative', 'Neutral']
        scores = [avg_pos, avg_neg, avg_neutral]
        colors = ['green', 'red', 'gray']
        bars = ax2.bar(labels, scores, color=colors, alpha=0.7)
        ax2.set_title('Average Sentiment Scores', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Score')
        ax2.set_ylim(0, max(scores) + 0.1)
        
        for bar, score in zip(bars, scores):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{score:.3f}', ha='center', va='bottom', fontsize=10)
        
        # Plot 3: Positive vs Negative trend
        ax3 = vis.subplot(2, 2, 3)
        ax3.plot(pages, positive_scores, marker='o', label='Positive', color='green', linewidth=2, markersize=6)
        ax3.plot(pages, negative_scores, marker='s', label='Negative', color='red', linewidth=2, markersize=6)
        ax3.set_title('Positive vs Negative Scores', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Page Number')
        ax3.set_ylabel('Score')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Distribution histogram
        ax4 = vis.subplot(2, 2, 4)
        ax4.hist(compound_scores, bins=min(10, len(compound_scores)), color='steelblue', alpha=0.7, edgecolor='black')
        ax4.axvline(x=sum(compound_scores)/len(compound_scores), color='red', linestyle='--', linewidth=2, label='Mean')
        ax4.set_title('Sentiment Score Distribution', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Compound Score')
        ax4.set_ylabel('Frequency')
        ax4.legend()
        
        vis.suptitle('Document Sentiment Analysis Dashboard', fontsize=14, fontweight='bold', y=0.995)
        vis.tight_layout()
        vis.show()
        
        
#----------------------------Driver code----------------------------------
def main_menu():
    """Main entry point for document analyst"""
    handle = Local_files_scraper()

    # LOCAL FILES
    print('\n' + '='*70)
    print('DOCUMENT SENTIMENT ANALYSIS TOOL')
    print('='*70)
    location = 'modules/F1-Sustainability-Update.pdf'

    pdf_numPages = handle.accessData(location)
    print(f'\nAnalyzing: {location}')
    print(f'Total Pages: {pdf_numPages}\n')

    all_sentiments = []
    
    print("Page Analysis Progress:")
    print("─" * 70)

    for pg in range(pdf_numPages):
        handle.Sentence_tokenizer(pg)
        handle.Word_tokenizer()
        handle.getRid_meaningless_xters()
        
        # Perform sentiment analysis
        page_sentiment = handle.analyze_sentiment(pg)
        all_sentiments.append(page_sentiment)

    print("─" * 70)
    
    # Generate overall summary after processing all pages
    if all_sentiments:
        handle.generate_sentiment_summary(all_sentiments)

if __name__ == "__main__":
    main_menu()
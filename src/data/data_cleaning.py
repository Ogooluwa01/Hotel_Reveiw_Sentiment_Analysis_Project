from src.data.data_ingestion import data_loader
import re
from src.logger import configure_logger
from src.exception import MyException

import sys
logging = configure_logger()

class DataCleaning:
    def clean_review(self,text)-> str:
        """ clean the review text by removing html tags, urls, special characters and converting to lowercase """
        text = str(text)
        text = re.sub(r'<.*?>', ' ', text)
        text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
        text = text.encode('ascii', 'ignore').decode('ascii')
        text = text.lower()
        text = re.sub(r'[^a-z0-9]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def clean_review_column(self, dataframe):
        """ apply text cleaning function to the 'review' column of the dataframe """
        try:
            customer_review_data = dataframe.copy()
            customer_review_data['cleaned_review_text'] = (customer_review_data["review_text"].map(self.clean_review))
            logging.info(customer_review_data.head())

            return customer_review_data
        except Exception as e:
            logging.error(f"error occured while cleaning the review column: {e}")
            raise MyException(e, sys)

def data_cleaner():    
    customer_data = data_loader()
    DataCleaningEngine = DataCleaning()
    cleaned_customer_review_data = DataCleaningEngine.clean_review_column(customer_data)

    return cleaned_customer_review_data

data_cleaner()
from src.logger import configure_logger
from src.exception import MyException
from sqlalchemy import create_engine, text
from  dotenv import load_dotenv
load_dotenv(override=True)
import pandas as pd
import os
import sys

logging = configure_logger()

class DataIngestion:
    def __init__(self):
        self.engine = create_engine(
            os.getenv("DATABASE_URL"),
            pool_pre_ping=True,
            pool_recycle=1800
        )
    def text_connection(self):
        """ test the postgresql connection """
        try:
            with self.engine.connect() as connection: 
                result = connection.execute(text("Select version();"))
                version = result.fetchone()

                logging.info(f"successfully connected to the database")
                logging.info(f"PostgreSQL version: {version[0]}")

                return True

        except Exception as e:
            raise MyException(e, sys)

    def load_table(self, table_name: str) -> pd.DataFrame:
        """ Load a complete table from the database into a pandas DataFrame """
        try:
            with self.engine.connect() as connection:
                query = text(f"SELECT * FROM {table_name};")
                result = connection.execute(query)
                df = pd.DataFrame(result.fetchall(), columns=result.keys())

                logging.info(f"Successfully loaded table '{table_name}' into DataFrame")
                return df

        except Exception as e:
            logging.error(f"Error connecting to the database: {e}")
            raise MyException(e, sys)

    def load_table(self, table_name: str) -> pd.DataFrame:
        """ Load a complete table from the database into a pandas DataFrame """
        try:
            query = text(f"SELECT * FROM {table_name};")
            dataframe = pd.read_sql(query, self.engine)

            logging.info(f"loaded {table_name}, it contains {dataframe.shape[0]} rows and {dataframe.shape[1]} columns")
            return dataframe
        except Exception as e:
            logging.error(f"error occured while connecting to the database: {e}")
            raise MyException(e, sys)
    def load_all_data(self):
        """ load all the required data from the database """
        try:
            hotels_detail =self.load_table("hotels")
            guest_data =self.load_table("guests")
            customer_reviews =self.load_table("reviews")
            booking_data =self.load_table("bookings")

            logging.info(hotels_detail.head())
            logging.info(f"data sucessfully loaded from the database")

            return {
                "hotels_detail": hotels_detail,
                "guest_data": guest_data,
                "customer_reviews": customer_reviews,
                "booking_data": booking_data
            }
        except Exception as e:
            logging.error(f"error occured while loading data from the database: {e}")   
        raise MyException(e, sys)

    def data_merger(self):
        """ merge the data from the different tables into a single DataFrame """
        try:
            data = self.load_all_data()

            hotels_detail = data["hotels_detail"]
            guest_data = data["guest_data"]
            customer_reviews = data["customer_reviews"]
            booking_data = data["booking_data"]

            customer_review_data = customer_reviews.merge(hotels_detail, on="hotel_id", how="inner")
            customer_review_data = customer_reviews.merge( guest_data, on="guest_id", how="inner")
            customer_review_data = customer_reviews.merge(booking_data, on=["booking_id", "guest_id"], how="inner")


            logging.info(f"data successfully merged into a single DataFrame with {customer_review_data.shape[0]} rows and {customer_review_data.shape[1]} columns")
            return customer_review_data
        except Exception as e:
            logging.error(f"error occured while merging data: {e}")
            raise MyException(e, sys)

    def close(self):
        self.engine.dispose()

def data_loader():
    ingestion = DataIngestion()
    if not ingestion.text_connection():
        raise SystemExit("Database connection failed. Exiting the program.")
    customer_review_data = ingestion.data_merger()
    return customer_review_data

data_loader()
import pandas as pd
import logging


logging.basicConfig(filename="./Output/import_format.txt",
                    filemode='w',
                    format='%(asctime)s %(levelname)s %(message)s',
                    datefmt='%H:%M:%S',
                    level=logging.INFO)
logging.getLogger('matplotlib.font_manager').disabled = True

df = pd.read_csv('Data\\T_ONTIME_REPORTING.csv')

logging.info("File read into dataframe")

#         | integer | integer | integer | integer      | string       | string |       integer |            integer |          integer |        integer |         integer |        integer |
col_names = ['YEAR',   'MONTH',  'DAY', 'DAY_OF_WEEK','ORG_AIRPORT','DEST_AIRPORT', 'SCHEDULED_DEPARTURE','DEPARTURE_TIME','DEPARTURE_DELAY','SCHEDULED_ARRIVAL','ARRIVAL_TIME','ARRIVAL_DELAY']

original_col_names = list(df.columns)

#rename columns to needed values
rename_map = dict(zip(original_col_names,col_names))
df.rename(columns = rename_map,inplace=True)

logging.info("Columns renamed")

logging.info("Data Imported and Formatted")
#write 
df.to_csv('Data/imported_data.csv',index=False)

logging.info("Data Exported to imported_data.csv")
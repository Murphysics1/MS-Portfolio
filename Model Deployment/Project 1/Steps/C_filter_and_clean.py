import pandas as pd
import numpy as np
import logging

logging.basicConfig(filename="./Output/filter_clean.txt",
                    filemode='w',
                    format='%(asctime)s %(levelname)s %(message)s',
                    datefmt='%H:%M:%S',
                    level=logging.INFO)
logging.getLogger('matplotlib.font_manager').disabled = True

#from aspect B
df = pd.read_csv("Data\\imported_data.csv")

logging.info("Imported data stored in dataframe")

#filter for ATL airport
df = df.loc[df['ORG_AIRPORT'] == 'ATL']

logging.info('Data filtered for Atlanta')

#Cleaning Step 1: remove rows that cannot be computed
df.dropna(subset=['DEPARTURE_TIME','SCHEDULED_DEPARTURE','SCHEDULED_ARRIVAL','ARRIVAL_TIME'], inplace=True)

logging.info("Rows that cannot be computed have been removed")

#Cleaning Step 2: try and recompute missing delay times
def time_calc(actual_time,planned_time,delay):

        if np.isnan(delay):
            if actual_time < planned_time:
                actual_time = actual_time + 2400
                
            return (np.floor(actual_time/100) - np.floor(planned_time/100))*60 + (actual_time%100 - planned_time%100)
        else:
            return delay

#Cleaning Step 2b: apply function to arrival datasets
df['ARR_DELAY_mod'] = df.apply(lambda x:time_calc(x['ARRIVAL_TIME'],x['SCHEDULED_ARRIVAL'],x['ARRIVAL_DELAY']),axis=1)

logging.info("Arrival delays calculated")

#Replace original arr_delay column with new filled column
df.drop(columns=['ARRIVAL_DELAY'],inplace=True)
df.rename(columns = {'ARR_DELAY_mod':'ARRIVAL_DELAY'},inplace=True)

#Cleaning Step 3: Convert to expected data type
d_types =   ['Int64', 'Int64', 'Int64', 'Int64', 'string', 'string', 'Int64' , 'Int64', 'Int64', 'Int64', 'Int64', 'Int64']
convert_map = dict(zip(list(df.columns),d_types))
df = df.astype(convert_map)

logging.info("Data types converted")

logging.info("Data Filtered and Cleaned")
#output to csv
df.to_csv('Data/cleaned_data.csv',index=False)

logging.info("Exported to cleaned_data.csv")

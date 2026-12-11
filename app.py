import streamlit as st
import pandas as pd
import numpy as np
import math
from geopy.geocoders import Nominatim
import os
import re

# --- Page Config ---
st.set_page_config(page_title="Shred Provider Finder", layout="wide")

# --- Helper Functions ---
def clean_price(price_str):
    """Extracts the lowest number from a price string like '$12-14' or '$6.00'"""
    if pd.isna(price_str) or price_str == '':
        return float('inf')
    numbers = re.findall(r'[\d.]+', str(price_str))
    if numbers:
        return float(min(numbers))
    return float('inf')

def haversine(p1, p2):
    """Calculate distance in miles between two lat/lon points"""
    R = 3959  # Radius of Earth in miles
    phi1, phi2 = math.radians(p1[0]), math.radians(p2[0])
    dphi = math.radians(p2[0] - p1[0])
    dlambda = math.radians(p2[1] - p1[1])
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    return 2 * R * math.asin(math.sqrt(a))

# --- Load Data (Fixed CSV format) ---
csv_data = """Company,"Coverage Area","State(s)","Price Low",Latitude,Longitude,Phone,Website,"Contact / Email","Coverage Type","Map Color"
"Affordable Shred","IL (Chicago greater area)","IL","$6.00",41.878100,-87.629800,"(217) 741-1577","https://www.affordableshred.com/contact-affordable-shred/","tom@affordableshred.com","Regional","#FFA500"
"Assured Document Destruction","Arizona/Nevada","AZ,NV","$3.00",33.448400,-112.074000,"(602) 759-5103","https://www.shreddingphx.com/contact-us","","Regional","#F6823B"
"CDR Global","Oklahoma City","OK","",35.467600,-97.516400,"(405) 749-7989","http://cdrglobal.com/contact-us","","Regional","#389F6C"
"Central TX Shredding","Austin","TX","",30.267200,-97.743100,"(512) 596-2835","https://centraltxshredding.com/service-request/","tim@centraltxshredding.com","Regional","#AF7E5D"
"Cybercrunch","Nationwide","Nationwide","$6.00",34.500000,-127.000000,"(412) 550-0018","https://ccrcyber.com/contact","jaker@ccrcyber.com","Nationwide","#6B7280"
"Data Recycling of New England","New England Area","CT,ME,MA,NH,RI,VT","$5.00",43.099500,-71.590533,"(508) 822-2054","https://datarecyclingne.com/contact-us/","info@datarecyclingne.com","Regional","#86A420"
"Digital Bridge","Milwaukee","WI","",43.038900,-87.906500,"(414) 436-5333","https://www.digitalbridge.ngo/contact","","Regional","#719D5C"
"Electronics Recycling of Minnesota","Minneapolis","MN","$4.00",44.977800,-93.265000,"(612) 444-7320","https://ecyclemn.com/contact/","info@ecyclemn.com","Regional","#C7A34A"
"Full Circle Electronics US","Chicago","IL","$7.00",41.898100,-87.629800,"(630) 335-7773","https://fullcircleelectronics.com/contact","Christophers@fcelect.com","Regional","#2A9B4B"
"Guardian Shred","Nationwide","Nationwide","$12.00",39.000000,-127.000000,"(201) 921-2611","https://guardiandata.com/get-a-quote/","jtateossian@Guardiandd.com","Nationwide","#6B7280"
"I.T. Refresh","Fort Collins","CO","",40.585300,-105.084400,"(970) 797-2934","https://itrefresh.org/contact-us","","Regional","#4A6BB3"
"Info Shred","North East Territory","CT,MA,NY","",42.321400,-73.332300,"(203) 717-4960","https://infoshred.com/contact-infoshred/","Mleclair@infoshred.com","Regional","#B6599B"
"Midwest Recycling Center","Kansas City","MO","$0.75",39.099700,-94.578600,"(314) 602-0079","https://mrcrecycling.net/contact-mrc","greg@midwrc.net","Regional","#2E7DB2"
"Pure Data Services","Wyandotte","MI","",42.214200,-83.149900,"(734) 283-3000","https://puredataservices.com/contact/","info@puredataservices.com","Regional","#5F5FD6"
"R.K. Black Inc.","Oklahoma","OK","",35.487600,-97.516400,"(405) 605-8888","https://www.rkblack.com/contact","esantos@rkblack.com","Regional","#9B4ABA"
"SafeWay Shredding","Detroit/Toledo","MI,OH","",42.331400,-83.045800,"(248) 347-0909","https://safewayshredding.com/","","Regional","#D16D8A"
"Secure On-Site Shredding,Inc","Irving","TX","$4.25",32.814000,-96.948900,"(214) 509-0134","https://www.secureonsiteshredding.com/contact-us/","tyler@secureonsiteshredding.com","Regional","#444BB6"
"Securis","Nationwide","Nationwide","$7.50",43.500000,-127.000000,"(301) 744-8042","https://securis.com/request-a-quote/","a.mcneill@securis.com","Nationwide","#6B7280"
"Shred Northwest Inc.","Boring","OR","",45.430400,-122.373100,"(503) 669-0460","https://shrednw.com/","ar@shrednw.com","Regional","#BA8D3C"
"Socal Data Destruction","Southern CA","CA","$6.00",34.000000,-117.500000,"(714) 336-7870","https://socaldatadestruction.com/contact/","info@socaldatadestruction.com","Regional","#245BDC"
"STS Recycling","Nationwide","Nationwide","$7.00",48.000000,-127.000000,"(903) 625-7294","https://www.stselectronicrecyclinginc.com/CONTACT-STS-PAGE","Estrellita.Galan@STSRecycle.com","Nationwide","#6B7280"
"Surplus Technologies","Boston","MA","$4.00",42.360100,-71.058900,"(617) 835-3200","https://surplustechnologysolutions.com/","LAUREN@SURPLUSTECHNOLOGYSOLUTIONS.COM","Regional","#3278CC"
"Viking Shred","Northern CA","CA","$4.00",39.200000,-121.500000,"(866) 547-5368","https://www.vikingshred.com/instant-quote","jrogers@vikingshred.com","Regional","#A6A600"
"XpresShred","Centennial","CO","",39.580700,-104.877200,"(303) 592-6000","http://xpresshred.com/contact-us/","rhoward@xpresshred.com","Regional","#A7794E"
"""

# Load the demo data
df = pd.read_csv(pd.io.common.StringIO(csv_data))

# --- Sidebar ---
st.sidebar.header("🔍 Search Criteria")
city = st.sidebar.text_input("City", "Seattle")
state_code = st.sidebar.text_input("State (Zip optional)", "WA")
max_distance = st.sidebar.slider("Max Distance (miles)", 50, 500, 150)

# --- Header ---
st.title("💻 Hard Drive Shred Provider Finder")
st.markdown("Use this tool to find the nearest or most cost-effective provider based on your Power BI master data.")

# --- Logic ---
if city and state_code:
    try:
        geolocator = Nominatim(user_agent="shred_finder_app")
        location = f"{city}, {state_code}, USA"
        location_data = geolocator.geocode(location, addressdetails=True)
        
        if not location_data:
            st.error("Could not find that location. Try a larger city.")
            st.stop()
        
        user_lat = location_data.latitude
        user_lon = location_data.longitude
        st.success(f"Location set: **{user_lat:.2f}, {user_lon:.2f}**")

        # 1. Calculate Distance for Regional Providers
        regional_df = df[df["Coverage Type"] == "Regional"].copy()
        nationwide_df = df[df["Coverage Type"] == "Nationwide"].copy()
        
        # Parse Prices
        for sub_df in [regional_df, nationwide_df]:
            sub_df['Price Num'] = sub_df['Price Low'].apply(clean_price)

        # Calc distance for Regional
        regional_df['Distance'] = regional_df.apply(
            lambda row: haversine((user_lat, user_lon), (row['Latitude'], row['Longitude'])), axis=1
        )
        # Filter regional by max distance
        regional_df = regional_df[regional_df['Distance'] <= max_distance]
        
        # Sort
        nationwide_df = nationwide_df.sort_values(by='Price Num')
        regional_df = regional_df.sort_values(by=['Distance', 'Price Num'])
        
        # Display Map
        st.subheader("📍 Map Overview")
        
        map_data = pd.DataFrame({
            "Lat": [user_lat] + list(regional_df['Latitude']) + list(nationwide_df['Latitude']),
            "Lon": [user_lon] + list(regional_df['Longitude']) + list(nationwide_df['Longitude']),
            "Label": [f"You ({city})"] + [f"{row['Company']} (${row['Price Num']})" if pd.notna(row['Price Num']) else row['Company'] for _, row in regional_df.iterrows()] + [f"{row['Company']} (Nationwide)" for _, row in nationwide_df.iterrows()]
        })
        
        st.map(map_data)

        # Display Results
        st.subheader("📋 Provider Options")
        
        with st.expander("Nearby Providers (Sorted by Distance/Price)"):
            with st.expander("Nearby Providers (Sorted by Distance/Price)"):
                if len(regional_df) == 0:
                    st.write("No providers within the selected radius.")
                else:
                    cols = ["Company", "Distance", "Price Num", "Phone", "Website"]
                    st.dataframe(regional_df[cols], hide_index=True, use_container_width=True)

        with st.expander("Nationwide Providers (Sorted by Price)"):
            st.write("These providers serve all US locations.")
            st.dataframe(nationwide_df[["Company", "Price Num", "Phone", "Website"]] )
            
    except Exception as e:
        st.error(f"Error getting location: {e}")

else:
    st.info("Enter a City and State in the sidebar to search.")

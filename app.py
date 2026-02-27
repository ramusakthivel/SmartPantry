import streamlit as st
import os
import json
import pandas as pd
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()

# Initialize Gemini Client
# It automatically picks up GEMINI_API_KEY from the environment
try:
    client = genai.Client()
except Exception as e:
    client = None
    st.error(f"Failed to initialize Gemini Client: {e}. Please ensure GEMINI_API_KEY is set in your .env file.")

# Set up Streamlit layout
st.set_page_config(page_title="Smart Pantry", page_icon="🍎", layout="wide")
st.title("🍎 Smart Pantry")
st.markdown("Upload a photo of your groceries to identify them, get estimated nutritional facts, and discover a smart recipe!")

# Helper function to call Gemini API
def analyze_image(image: Image.Image) -> dict:
    prompt = """
    Analyze this image of groceries/pantry items.
    Identify the items and estimate the nutritional value (Calories, Protein in grams, Carbs in grams) for a standard serving of each identified item.
    Then, suggest a single, creative "Smart Recipe" that utilizes as many of these ingredients as possible.
    
    Return the result strictly as a JSON object with the following schema:
    {
      "items": [
        {
          "name": "string",
          "calories_estimate": number,
          "protein_g": number,
          "carbs_g": number
        }
      ],
      "recipe_title": "string",
      "recipe_markdown": "string (markdown format containing ingredients list and instructions)"
    }
    """
    
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        temperature=0.7
    )
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[image, prompt],
            config=config
        )
    except Exception as e:
        if "429" in str(e) or "quota" in str(e).lower():
            st.error("API Quota Exceeded. Please ensure your API key has billing enabled or sufficient free tier quota.")
            return None
        st.error(f"API Error: {e}")
        return None
    
    # Parse the JSON response
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        st.error("Error parsing the JSON response from Gemini.")
        st.code(response.text)
        return None

# Sidebar or main area for Upload
uploaded_file = st.file_uploader("Drag and drop your grocery image here", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_container_width=True)
    
    if st.button("Analyze Groceries", type="primary"):
        if not client:
            st.error("Gemini API Client is not configured. Please check your .env file.")
        else:
            with st.spinner("Analyzing with Gemini 3.1 Pro..."):
                result = analyze_image(image)
                
                if result:
                    st.success("Analysis Complete!")
                    
                    st.subheader("🛒 Identified Items & Nutrition Estimate")
                    if "items" in result and len(result["items"]) > 0:
                        df = pd.DataFrame(result["items"])
                        
                        # Rename columns for display
                        df = df.rename(columns={
                            "name": "Item Name",
                            "calories_estimate": "Calories",
                            "protein_g": "Protein (g)",
                            "carbs_g": "Carbs (g)"
                        })
                        
                        st.dataframe(df, use_container_width=True)
                    else:
                        st.info("No items were distinctly identified.")
                    
                    st.divider()
                    
                    st.subheader(f"👨‍🍳 Smart Recipe: {result.get('recipe_title', 'Suggested Recipe')}")
                    st.markdown(result.get("recipe_markdown", "No recipe generated."))

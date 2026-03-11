import streamlit as st
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
from scrapers.mercadona import MercadonaScraper
from scrapers.lidl import LidlScraper
from scrapers.carrefour import CarrefourScraper
from scrapers.aldi import AldiScraper
import urllib.parse

# Page config
st.set_page_config(
    page_title="Comparador de Precios de Supermercados",
    page_icon="🛒",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .product-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.2s;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .product-card:hover {
        transform: translateY(-5px);
    }
    .price-tag {
        font-size: 1.5em;
        font-weight: bold;
        color: #0068c9;
    }
    .supermarket-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        color: white;
        font-weight: bold;
        margin-bottom: 8px;
        font-size: 0.8em;
    }
    .Mercadona { background-color: #007a3d; }
    .Lidl { background-color: #0050aa; }
    .Carrefour { background-color: #2b56a6; }
    .Aldi { background-color: #00205b; }
    
    .external-link-card {
        border: 2px dashed #ccc;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        background-color: #fafafa;
    }
    
    #scrollToTopBtn {
        display: block; /* Always visible */
        position: fixed;
        bottom: 25px;
        right: 25px;
        z-index: 999999;
        font-size: 24px;
        width: 50px;
        height: 50px;
        border: none;
        outline: none;
        background-color: #0068c9;
        color: white;
        cursor: pointer;
        border-radius: 50%;
        box-shadow: 0 4px 8px rgba(0,0,0,0.3);
        transition: all 0.3s ease;
        text-align: center;
        line-height: 50px;
        padding: 0;
        text-decoration: none; /* For the anchor tag */
    }
    #scrollToTopBtn:hover {
        background-color: #004b91;
        transform: scale(1.1);
        color: white;
    }
</style>

<!-- Anchor target at the very top -->
<div id="top-of-page" style="position: absolute; top: -100px; left: 0;"></div>

<!-- Button is now a Link -->
<a href="#top-of-page" id="scrollToTopBtn" title="Volver arriba">⬆️</a>
""", unsafe_allow_html=True)

st.title("🛒 Comparador de Precios de Supermercados")
st.markdown("""
Busca un producto y compara precios.
""")

# Search bar
query = st.text_input("¿Qué producto buscas?", placeholder="Ej: Café, Aceite, Leche, Fruta...")

with st.expander("ℹ️ Consejos de búsqueda"):
    st.markdown("""
    *   **Mercadona:** Este buscador funciona mejor con **categorías generales** (ej: "Fruta", "Verdura").
    *   **Lidl:** Usa términos **específicos** (ej: "Leche entera", "Tomate frito") para evitar redirecciones a páginas de información.
    *   **Carrefour:** Búsqueda directa disponible.
    *   **Precios por peso:** Si el producto se vende a granel, verás el precio por kg/litro en gris.
    """)

if query:
    st.divider()
    
    st.divider()

    def display_products(store_name, products, search_url, color):
        st.subheader(f"{store_name}")
        if products:
            cols = st.columns(3)
            for i, product in enumerate(products):
                with cols[i % 3]:
                    st.markdown(f"""
<div class="product-card">
<div>
<span class="supermarket-badge {store_name}">{store_name}</span>
<div style="height: 150px; overflow: hidden; display: flex; align-items: center; justify-content: center; margin-bottom: 10px;">
<img src="{product['image_url']}" style="max-height: 100%; max-width: 100%; object-fit: contain;">
</div>
<h4 style="margin: 0; font-size: 1rem;">{product['name']}</h4>
</div>
<div>
<p class="price-tag">{product['price']:.2f}€</p>
{f'<p style="color: #666; font-size: 0.85em; margin-top: -10px;">{product["reference_price"]}</p>' if product.get("reference_price") else ""}
<a href="{product['url']}" target="_blank" style="text-decoration: none;">
<div style="background-color: {color}; color: white; padding: 8px; text-align: center; border-radius: 5px; font-weight: bold;">
Ver en {store_name}
</div>
</a>
</div>
</div>
""", unsafe_allow_html=True)
        else:
            st.warning(f"No se encontraron productos en {store_name} o la búsqueda automática ha sido bloqueada.")
            if search_url:
                st.link_button(f"Ver resultados en {store_name} (Web)", search_url)

    # 1. Mercadona
    with st.spinner(f"Buscando en Mercadona..."):
        try:
            m_scraper = MercadonaScraper()
            m_results = m_scraper.search_product(query)
            if m_results: m_results.sort(key=lambda x: x['price'])
            display_products("Mercadona", m_results, f"https://tienda.mercadona.es/search-results?query={query}", "#007a3d")
        except Exception as e:
            st.error(f"Error en Mercadona: {e}")

    st.divider()

    # 2. Carrefour
    with st.spinner(f"Buscando en Carrefour..."):
        try:
            c_scraper = CarrefourScraper()
            c_results = c_scraper.search_product(query)
            if c_results: c_results.sort(key=lambda x: x['price'])
            display_products("Carrefour", c_results, f"https://www.carrefour.es/?q={query}", "#2b56a6")
        except Exception as e:
            st.error(f"Error en Carrefour: {e}")
            st.link_button("Ir a Carrefour", f"https://www.carrefour.es/?q={query}")

    st.divider()

    # 3. Lidl
    with st.spinner(f"Buscando en Lidl..."):
        try:
            l_scraper = LidlScraper()
            l_results = l_scraper.search_product(query)
            # Filter dummy results just in case
            l_results = [p for p in l_results if p['price'] > 0 and "LÁCTICOS" not in p['name'].upper()]
            if l_results: l_results.sort(key=lambda x: x['price'])
            
            # Encode query for URL
            encoded_query = urllib.parse.quote(query)
            display_products("Lidl", l_results, f"https://www.lidl.es/es/search?query={encoded_query}", "#0050aa")
        except Exception as e:
            st.error(f"Error en Lidl: {e}")
            st.link_button("Ir a Lidl", f"https://www.lidl.es/es/search?query={urllib.parse.quote(query)}")

    st.divider()

    # 4. Aldi
    with st.spinner(f"Buscando en Aldi..."):
        try:
            a_scraper = AldiScraper()
            a_results = a_scraper.search_product(query)
            if a_results: a_results.sort(key=lambda x: x['price'])
            
            # Construct complex Aldi URL
            aldi_params = {
                "q": query,
                "query": query,
                "configure[clickAnalytics]": "true",
                "indices[prod_es_es_es_offers][configure][clickAnalytics]": "true",
                "indices[prod_es_es_es_offers][configure][hitsPerPage]": "12",
                "indices[prod_es_es_es_assortment][configure][clickAnalytics]": "true",
                "indices[prod_es_es_es_assortment][configure][hitsPerPage]": "12",
                "indices[prod_es_es_es_recipes][configure][clickAnalytics]": "true",
                "indices[prod_es_es_es_recipes][configure][hitsPerPage]": "12"
            }
            aldi_url = "https://www.aldi.es/busqueda.html?" + urllib.parse.urlencode(aldi_params)
            
            display_products("Aldi", a_results, aldi_url, "#00205b")
        except Exception as e:
             st.error(f"Error en Aldi: {e}")
             # Re-construct URL for error case too for consistency
             aldi_params_err = {
                "q": query,
                "query": query,
                 "configure[clickAnalytics]": "true",
                "indices[prod_es_es_es_offers][configure][clickAnalytics]": "true",
                "indices[prod_es_es_es_offers][configure][hitsPerPage]": "12"
             }
             st.link_button("Ir a Aldi", "https://www.aldi.es/busqueda.html?" + urllib.parse.urlencode(aldi_params_err))


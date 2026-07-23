from flask import Flask, request, jsonify, render_template_string
import requests
from bs4 import BeautifulSoup
import re
import yfinance as yf
from datetime import datetime
import xml.etree.ElementTree as ET

app = Flask(__name__)

# ==========================================
# 1. FRONTEND: HTML, CSS y JavaScript
# ==========================================
HTML_PAGE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Buscador de Acciones - Finviz & Yahoo</title>
    <style>
        /* VARIABLES CSS PARA MODO CLARO Y OSCURO */
        :root {
            --bg-color: #f4f7f6; --text-color: #333333; --card-bg: #ffffff;
            --card-shadow: rgba(0,0,0,0.1); --primary-color: #3498db; --primary-hover: #2980b9;
            --box-bg: #f8f9fa; --border-color: #e1e8ed; --label-color: #7f8c8d; --news-bg: #eef2f5;
            --sidebar-bg: #ffffff;
        }

        [data-theme="dark"] {
            --bg-color: #121212; --text-color: #e0e0e0; --card-bg: #1e1e1e;
            --card-shadow: rgba(0,0,0,0.5); --primary-color: #bb86fc; --primary-hover: #9965f4;
            --box-bg: #2c2c2c; --border-color: #444444; --label-color: #aaaaaa; --news-bg: #252525;
            --sidebar-bg: #1e1e1e;
        }

        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            background-color: var(--bg-color); color: var(--text-color); 
            display: flex; justify-content: center; padding: 40px 20px; gap: 20px;
            transition: 0.3s; margin: 0; min-height: 100vh; align-items: flex-start;
        }

        .layout-wrapper { display: flex; gap: 20px; width: 100%; max-width: 900px; }
        
        .sidebar { background: var(--sidebar-bg); padding: 20px; border-radius: 10px; box-shadow: 0 4px 10px var(--card-shadow); width: 200px; min-height: 400px; }
        .sidebar h3 { margin-top: 0; text-align: center; border-bottom: 1px solid var(--border-color); padding-bottom: 10px; color: var(--text-color);}
        
        .btn-clear { width: 100%; padding: 10px; margin-bottom: 15px; background-color: #e74c3c; color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 14px; font-weight: bold; transition: 0.3s; }
        .btn-clear:hover { background-color: #c0392b; }

        .history-list { list-style: none; padding: 0; margin: 0; }
        .history-item { display: flex; justify-content: space-between; align-items: center; padding: 10px; border-bottom: 1px solid var(--border-color); }
        .history-item span { font-weight: bold; cursor: pointer; color: var(--primary-color); }
        .history-item span:hover { text-decoration: underline; }
        .history-item button { background: transparent; color: #e74c3c; border: 1px solid #e74c3c; border-radius: 4px; padding: 2px 6px; cursor: pointer; font-size: 12px; font-weight: bold;}
        .history-item button:hover { background: #e74c3c; color: white; }

        .container { background: var(--card-bg); padding: 30px; border-radius: 10px; box-shadow: 0 4px 10px var(--card-shadow); flex: 1; transition: 0.3s; }
        
        .theme-toggle { position: absolute; top: 20px; right: 20px; background: transparent; border: 2px solid var(--primary-color); color: var(--text-color); padding: 8px 15px; border-radius: 20px; cursor: pointer; font-weight: bold; transition: 0.3s; }
        .theme-toggle:hover { background: var(--primary-color); color: var(--bg-color); }

        h1, .results h2, .price-reg { color: var(--text-color); }
        h1 { text-align: center; margin-top: 0; }
        
        .search-box { display: flex; gap: 10px; margin-bottom: 20px; }
        input { flex: 1; padding: 12px; border: 1px solid var(--border-color); border-radius: 5px; font-size: 16px; text-transform: uppercase; background: var(--bg-color); color: var(--text-color); transition: 0.3s;}
        .btn-search { padding: 12px 20px; background-color: var(--primary-color); color: white; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; font-weight: bold; transition: 0.3s;}
        .btn-search:hover { background-color: var(--primary-hover); }
        
        #loading { display: none; text-align: center; color: var(--label-color); font-style: italic; margin-top: 20px; }
        #error { display: none; color: #e74c3c; background: #fadbd8; padding: 10px; border-radius: 5px; text-align: center; margin-top: 10px; }
        
        .results { display: none; margin-top: 20px; border-top: 1px solid var(--border-color); padding-top: 20px; position: relative;}
        
        .source-toggle { display: block; margin: 0 auto 20px auto; padding: 8px 15px; border: 2px solid #8e44ad; background: transparent; color: var(--text-color); border-radius: 20px; cursor: pointer; font-weight: bold; transition: 0.3s; }
        .source-toggle:hover { background: #8e44ad; color: white; }

        .header-section { text-align: center; margin-bottom: 25px; }
        .header-section h2 { margin: 0 0 15px 0; font-size: 28px; }
        .source-badge { font-size: 12px; background: #27ae60; color: white; padding: 3px 8px; border-radius: 10px; vertical-align: middle; margin-left: 10px;}
        
        .price-box { display: inline-flex; flex-direction: column; align-items: center; background: var(--box-bg); padding: 15px 25px; border-radius: 8px; border: 1px solid var(--border-color); width: 80%; transition: 0.3s;}
        .price-reg { font-size: 22px; font-weight: bold; margin-bottom: 5px;}
        .price-ext { font-size: 14px; color: var(--label-color); font-weight: bold; border-top: 1px solid var(--border-color); padding-top: 5px; width: 100%; text-align: center;}
        
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 20px; }
        .data-item { background: var(--box-bg); padding: 10px 15px; border-radius: 5px; border-left: 4px solid var(--primary-color); transition: 0.3s;}
        .data-label { font-size: 12px; color: var(--label-color); text-transform: uppercase; font-weight: bold; }
        .data-value { font-size: 16px; font-weight: bold; margin-top: 5px;}
        .news-box { background: var(--news-bg); padding: 15px; border-radius: 5px; transition: 0.3s;}
        .news-box a { color: var(--primary-color); text-decoration: none; }
        .news-box a:hover { text-decoration: underline; }

        @media (max-width: 768px) {
            .layout-wrapper { flex-direction: column-reverse; }
            .sidebar { width: auto; min-height: auto; }
        }
    </style>
</head>
<body>

    <button class="theme-toggle" id="themeToggle">🌙 Tema Oscuro</button>

    <div class="layout-wrapper">
        
        <!-- SIDEBAR DE HISTORIAL -->
        <div class="sidebar">
            <h3>Historial</h3>
            <button class="btn-clear" onclick="clearHistory()">🗑️ Borrar Todo</button>
            <ul class="history-list" id="historyList"></ul>
        </div>

        <!-- CONTENEDOR PRINCIPAL -->
        <div class="container">
            <h1>Consultor de Acciones</h1>
            
            <div class="search-box">
                <input type="text" id="tickerInput" placeholder="Ej. AAPL, TSLA, MSFT" onkeypress="if(event.key === 'Enter') searchStock()">
                <button class="btn-search" onclick="searchStock()">Buscar</button>
            </div>

            <div id="loading">Buscando datos, por favor espera...</div>
            <div id="error"></div>

            <div class="results" id="results">
                <button class="source-toggle" id="sourceToggleBtn" onclick="toggleSource()">Cambiar a Yahoo Finance</button>

                <div class="header-section">
                    <h2><span id="res-ticker"></span> <span style="font-size: 16px; color: var(--label-color); font-weight: normal;">(<span id="res-exchange"></span>)</span> <span class="source-badge" id="sourceBadge">Finviz</span></h2>
                    
                    <div class="price-box">
                        <div class="price-reg">
                            Reg. Hours: $<span id="res-price-reg">-</span> 
                            <span id="res-change-reg" style="font-size: 18px;">(-)</span>
                        </div>
                        <div class="price-ext">
                            Pre/After Market: $<span id="res-price-ext">-</span> 
                            <span id="res-change-ext">(-)</span>
                        </div>
                    </div>
                </div>
                
                <div class="grid">
                    <div class="data-item"><div class="data-label">Market Cap</div><div class="data-value" id="res-mcap">-</div></div>
                    <div class="data-item"><div class="data-label">Country</div><div class="data-value" id="res-country">-</div></div>
                    <div class="data-item"><div class="data-label">Shs Float</div><div class="data-value" id="res-float">-</div></div>
                    <div class="data-item"><div class="data-label">Sector</div><div class="data-value" id="res-sector">-</div></div>
                    <div class="data-item"><div class="data-label">Shs Outstand</div><div class="data-value" id="res-outstand">-</div></div>
                    <div class="data-item"><div class="data-label">Industry</div><div class="data-value" id="res-industry">-</div></div>
                    <div class="data-item"><div class="data-label">Inst Own</div><div class="data-value" id="res-instown">-</div></div>
                </div>

                <div class="news-box">
                    <div class="data-label" style="margin-bottom: 5px;">Última Noticia</div>
                    <div id="res-news" style="font-size: 15px;">-</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // --- TEMA OSCURO ---
        const toggleBtn = document.getElementById('themeToggle');
        if (localStorage.getItem('theme') === 'dark') {
            document.body.setAttribute('data-theme', 'dark');
            toggleBtn.textContent = '☀️ Tema Claro';
        }
        toggleBtn.addEventListener('click', () => {
            if (document.body.getAttribute('data-theme') === 'dark') {
                document.body.removeAttribute('data-theme');
                localStorage.setItem('theme', 'light');
                toggleBtn.textContent = '🌙 Tema Oscuro';
            } else {
                document.body.setAttribute('data-theme', 'dark');
                localStorage.setItem('theme', 'dark');
                toggleBtn.textContent = '☀️ Tema Claro';
            }
        });

        // --- GESTIÓN DE HISTORIAL ---
        let searchHistory = JSON.parse(localStorage.getItem('stockHistory') || '[]');

        function renderHistory() {
            const list = document.getElementById('historyList');
            list.innerHTML = '';
            searchHistory.forEach(ticker => {
                const li = document.createElement('li');
                li.className = 'history-item';
                li.innerHTML = `
                    <span onclick="searchStock('${ticker}')">${ticker}</span>
                    <button onclick="removeHistory('${ticker}')">X</button>
                `;
                list.appendChild(li);
            });
        }

        function addHistory(ticker) {
            if (!searchHistory.includes(ticker)) {
                searchHistory.unshift(ticker);
                if (searchHistory.length > 15) searchHistory.pop(); // Aumentado a 15 items máximo
                localStorage.setItem('stockHistory', JSON.stringify(searchHistory));
                renderHistory();
            }
        }

        function removeHistory(ticker) {
            searchHistory = searchHistory.filter(t => t !== ticker);
            localStorage.setItem('stockHistory', JSON.stringify(searchHistory));
            renderHistory();
        }

        function clearHistory() {
            searchHistory = [];
            localStorage.removeItem('stockHistory');
            renderHistory();
        }

        renderHistory();

        // --- GESTIÓN DE DATOS Y ALTERNANCIA ---
        let currentStockData = null;
        let currentSource = 'finviz'; 

        function colorizeChange(element, changeValue) {
            if (changeValue === "N/A" || !changeValue) {
                element.style.color = 'var(--label-color)';
            } else if (changeValue.includes('-')) {
                element.style.color = '#e74c3c'; 
            } else {
                element.style.color = '#27ae60'; 
            }
        }

        function renderData() {
            if (!currentStockData) return;
            const data = currentStockData[currentSource]; 

            document.getElementById('res-ticker').textContent = currentStockData.ticker;
            document.getElementById('res-exchange').textContent = data.exchange;
            
            document.getElementById('res-price-reg').textContent = data.price_reg;
            const changeRegEl = document.getElementById('res-change-reg');
            changeRegEl.textContent = `(${data.change_reg})`;
            colorizeChange(changeRegEl, data.change_reg);

            document.getElementById('res-price-ext').textContent = data.price_ext;
            const changeExtEl = document.getElementById('res-change-ext');
            changeExtEl.textContent = `(${data.change_ext})`;
            colorizeChange(changeExtEl, data.change_ext);

            document.getElementById('res-country').textContent = data.country;
            document.getElementById('res-sector').textContent = data.sector;
            document.getElementById('res-industry').textContent = data.industry;
            document.getElementById('res-mcap').textContent = data.market_cap;
            document.getElementById('res-float').textContent = data.shs_float;
            document.getElementById('res-outstand').textContent = data.shs_outstand;
            document.getElementById('res-instown').textContent = data.inst_own;

            const newsContainer = document.getElementById('res-news');
            if (data.news_link !== "#" && data.news_headline !== "N/A") {
                newsContainer.innerHTML = `<strong>${data.news_date}</strong>: <a href="${data.news_link}" target="_blank">${data.news_headline}</a>`;
            } else {
                newsContainer.textContent = "No se encontraron noticias recientes.";
            }

            const toggleBtn = document.getElementById('sourceToggleBtn');
            const badge = document.getElementById('sourceBadge');
            
            if (currentSource === 'finviz') {
                toggleBtn.textContent = 'Cambiar a Yahoo Finance';
                badge.textContent = 'Finviz';
                badge.style.background = '#27ae60'; 
            } else {
                toggleBtn.textContent = 'Cambiar a Finviz';
                badge.textContent = 'Yahoo Finance';
                badge.style.background = '#8e44ad'; 
            }
        }

        function toggleSource() {
            currentSource = currentSource === 'finviz' ? 'yahoo' : 'finviz';
            renderData();
        }

        async function searchStock(historyTicker = null) {
            const inputElement = document.getElementById('tickerInput');
            const ticker = historyTicker || inputElement.value.trim().toUpperCase();
            if (!ticker) return;

            // Vaciamos el cuadro de texto inmediatamente para agilizar la siguiente búsqueda
            inputElement.value = '';

            const resultsDiv = document.getElementById('results');
            const loadingDiv = document.getElementById('loading');
            const errorDiv = document.getElementById('error');

            resultsDiv.style.display = 'none';
            errorDiv.style.display = 'none';
            loadingDiv.style.display = 'block';

            try {
                const response = await fetch(`/api/stock?ticker=${ticker}`);
                const data = await response.json();

                if (!response.ok) throw new Error(data.error || 'Error al obtener datos.');

                currentStockData = data;
                currentSource = 'finviz'; 
                
                addHistory(ticker);
                renderData();

                loadingDiv.style.display = 'none';
                resultsDiv.style.display = 'block';

            } catch (error) {
                loadingDiv.style.display = 'none';
                errorDiv.textContent = error.message;
                errorDiv.style.display = 'block';
            }
        }
    </script>
</body>
</html>
"""

# ==========================================
# 2. BACKEND: Rutas de Flask y Web Scraping
# ==========================================

def format_large_number(num):
    if not num or num == "N/A": return "N/A"
    try:
        num = float(num)
        if num >= 1e12: return f"{num/1e12:.2f}T"
        if num >= 1e9: return f"{num/1e9:.2f}B"
        if num >= 1e6: return f"{num/1e6:.2f}M"
        return f"{num:,.2f}"
    except:
        return "N/A"

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

@app.route('/api/stock', methods=['GET'])
def get_stock_data():
    ticker = request.args.get('ticker', '').strip().upper()
    if not ticker:
        return jsonify({'error': 'Debes enviar un Ticker válido'}), 400

    finviz_data = {}
    yahoo_data = {
        'price_reg': 'N/A', 'change_reg': 'N/A', 'price_ext': 'N/A', 'change_ext': 'N/A',
        'market_cap': 'N/A', 'shs_float': 'N/A', 'shs_outstand': 'N/A', 'inst_own': 'N/A',
        'exchange': 'N/A', 'country': 'N/A', 'sector': 'N/A', 'industry': 'N/A',
        'news_headline': 'N/A', 'news_link': '#', 'news_date': 'N/A'
    }

    # ==========================================
    # EXTRACCIÓN DE FINVIZ
    # ==========================================
    url = f"https://finviz.com/quote.ashx?t={ticker}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return jsonify({'error': f'No se encontró el ticker {ticker}.'}), 404

        soup = BeautifulSoup(response.text, 'html.parser')

        def get_table_value(label_text):
            try:
                tds = soup.find_all('td')
                for td in tds:
                    if td.get_text(strip=True) == label_text:
                        next_td = td.find_next_sibling('td')
                        if next_td: return next_td.get_text(strip=True)
            except: pass
            return "N/A"

        def get_profile_link(regex_pattern):
            try:
                link = soup.find('a', href=re.compile(regex_pattern))
                return link.get_text(strip=True) if link else "N/A"
            except: return "N/A"

        finviz_data['market_cap'] = get_table_value('Market Cap')
        finviz_data['shs_float'] = get_table_value('Shs Float')
        finviz_data['shs_outstand'] = get_table_value('Shs Outstand')
        finviz_data['inst_own'] = get_table_value('Inst Own')
        
        finviz_data['price_reg'] = get_table_value('Price')
        finviz_data['change_reg'] = get_table_value('Change')

        finviz_data['price_ext'] = "N/A"
        finviz_data['change_ext'] = "N/A"
        try:
            ext_label = soup.find(string=re.compile(r'(Aftermarket|Pre-Market|After Hours)', re.IGNORECASE))
            if ext_label:
                box = ext_label.parent
                for _ in range(4):
                    if box and box.find('strong', class_='quote-price_price'): break
                    if box: box = box.parent
                
                if box:
                    price_tag = box.find('strong', class_='quote-price_price')
                    if price_tag: finviz_data['price_ext'] = price_tag.get_text(strip=True)
                    
                    pct_label = box.find(string=re.compile(r'Percentage change', re.IGNORECASE))
                    if pct_label and pct_label.parent and pct_label.parent.parent:
                        pct_text = pct_label.parent.parent.get_text(separator=" ", strip=True)
                        match = re.search(r'\(\s*([+-]?[0-9.,]+%)\s*\)', pct_text)
                        if match: finviz_data['change_ext'] = match.group(1)
                    
                    if finviz_data['change_ext'] == "N/A":
                        box_text = box.get_text(separator=" ", strip=True)
                        match_fallback = re.search(r'\(\s*([+-]?[0-9.,]+%)\s*\)', box_text)
                        if match_fallback: finviz_data['change_ext'] = match_fallback.group(1)
        except: pass

        finviz_data['exchange'] = get_profile_link(r'exch_')
        finviz_data['country'] = get_profile_link(r'geo_')
        finviz_data['sector'] = get_profile_link(r'sec_')
        finviz_data['industry'] = get_profile_link(r'ind_')

        finviz_data['news_headline'], finviz_data['news_link'], finviz_data['news_date'] = "N/A", "#", "N/A"
        try:
            news_table = soup.find(id='news-table')
            if news_table:
                first_row = news_table.find('tr')
                if first_row:
                    a_tag = first_row.find('a')
                    if a_tag:
                        finviz_data['news_headline'] = a_tag.get_text(strip=True)
                        finviz_data['news_link'] = "https://finviz.com" + a_tag['href'] if a_tag['href'].startswith('/') else a_tag['href']
                    date_td = first_row.find('td')
                    if date_td: finviz_data['news_date'] = date_td.get_text(strip=True)
        except: pass

    except Exception as e:
        return jsonify({'error': f'Error en Finviz: {str(e)}'}), 500

    # ==========================================
    # EXTRACCIÓN DE YAHOO FINANCE
    # ==========================================
    try:
        yt = yf.Ticker(ticker)
        info = yt.info

        if 'regularMarketPrice' in info or 'currentPrice' in info:
            yahoo_data['price_reg'] = str(round(info.get('currentPrice', info.get('regularMarketPrice', 0)), 2))
            
            c_pct = info.get('regularMarketChangePercent')
            if c_pct is not None:
                yahoo_data['change_reg'] = f"{c_pct:+.2f}%"
            else:
                yahoo_data['change_reg'] = "N/A"

            p_price = info.get('postMarketPrice') or info.get('preMarketPrice')
            if p_price:
                yahoo_data['price_ext'] = str(round(p_price, 2))
                p_pct = info.get('postMarketChangePercent') or info.get('preMarketChangePercent')
                if p_pct is not None:
                    yahoo_data['change_ext'] = f"{p_pct:+.2f}%"

            yahoo_data['market_cap'] = format_large_number(info.get('marketCap'))
            yahoo_data['shs_float'] = format_large_number(info.get('floatShares'))
            yahoo_data['shs_outstand'] = format_large_number(info.get('sharesOutstanding'))
            
            inst_pct = info.get('heldPercentInstitutions')
            yahoo_data['inst_own'] = f"{inst_pct * 100:.2f}%" if inst_pct else "N/A"

            yahoo_data['exchange'] = info.get('exchange', 'N/A')
            yahoo_data['country'] = info.get('country', 'N/A')
            yahoo_data['sector'] = info.get('sector', 'N/A')
            yahoo_data['industry'] = info.get('industry', 'N/A')

        # --- EXTRACCIÓN DE NOTICIAS YAHOO VÍA RSS ---
        try:
            rss_url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US"
            rss_response = requests.get(rss_url, headers=headers, timeout=5)
            if rss_response.status_code == 200:
                root = ET.fromstring(rss_response.text)
                item = root.find('.//item') 
                if item is not None:
                    title_tag = item.find('title')
                    link_tag = item.find('link')
                    pubdate_tag = item.find('pubDate')
                    
                    if title_tag is not None:
                        yahoo_data['news_headline'] = title_tag.text
                    if link_tag is not None:
                        yahoo_data['news_link'] = link_tag.text
                    if pubdate_tag is not None:
                        raw_date = pubdate_tag.text
                        parts = raw_date.split(' ')
                        if len(parts) >= 4:
                            yahoo_data['news_date'] = f"{parts[2]}-{parts[1]}-{parts[3][2:]}"
                        else:
                            yahoo_data['news_date'] = raw_date[:11]
        except Exception:
            pass

    except Exception:
        pass 

    return jsonify({
        'ticker': ticker,
        'finviz': finviz_data,
        'yahoo': yahoo_data
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)

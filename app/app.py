#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IP Calculator - Расчет подсетей IPv4
"""

from flask import Flask, render_template_string, request, jsonify
import ipaddress
from datetime import datetime

app = Flask(__name__)

# HTML шаблон
HTML = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IP Calculator - Расчет подсетей</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            background: linear-gradient(135deg, #1a2980 0%, #26d0ce 100%);
            min-height: 100vh; 
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        header {
            background: linear-gradient(90deg, #2c3e50 0%, #3498db 100%);
            color: white;
            padding: 25px;
            text-align: center;
        }
        header h1 {
            font-size: 2.2em;
            margin-bottom: 10px;
        }
        header p {
            opacity: 0.9;
            font-size: 1.1em;
        }
        .input-section {
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 1px solid #dee2e6;
        }
        .input-row {
            display: flex;
            gap: 20px;
            margin-bottom: 25px;
        }
        @media (max-width: 768px) {
            .input-row {
                flex-direction: column;
                gap: 15px;
            }
        }
        .input-group {
            flex: 1;
        }
        .input-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
            font-size: 1.1em;
        }
        .input-group input, .input-group select {
            width: 100%;
            padding: 14px 18px;
            border: 2px solid #ced4da;
            border-radius: 8px;
            font-size: 16px;
            transition: all 0.3s;
            background: white;
        }
        .input-group input:focus, .input-group select:focus {
            outline: none;
            border-color: #3498db;
            box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.2);
        }
        .btn-calculate {
            background: linear-gradient(90deg, #3498db 0%, #2c3e50 100%);
            color: white;
            border: none;
            padding: 16px 40px;
            border-radius: 8px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            display: block;
            width: 100%;
            margin-top: 10px;
        }
        .btn-calculate:hover {
            transform: translateY(-2px);
            box-shadow: 0 7px 14px rgba(0,0,0,0.2);
            background: linear-gradient(90deg, #2980b9 0%, #1a252f 100%);
        }
        .results-section {
            padding: 30px;
        }
        .results-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
            padding-bottom: 15px;
            border-bottom: 2px solid #e9ecef;
        }
        .results-header h2 {
            color: #2c3e50;
            font-size: 1.8em;
        }
        .network-type {
            background: #3498db;
            color: white;
            padding: 6px 15px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 14px;
        }
        .results-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        .result-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            border-left: 5px solid #3498db;
        }
        .result-card h3 {
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 1.3em;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .result-card h3::before {
            content: "✓";
            background: #3498db;
            color: white;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
        }
        .result-item {
            display: flex;
            justify-content: space-between;
            margin-bottom: 12px;
            padding-bottom: 10px;
            border-bottom: 1px dashed #dee2e6;
        }
        .result-label {
            font-weight: 600;
            color: #495057;
        }
        .result-value {
            font-family: 'Courier New', monospace;
            font-weight: bold;
            color: #2c3e50;
            background: white;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 15px;
        }
        .hosts-count {
            background: linear-gradient(135deg, #3498db 0%, #2c3e50 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            text-align: center;
            margin: 25px 0;
        }
        .hosts-count .number {
            font-size: 3em;
            font-weight: bold;
            margin: 10px 0;
        }
        .hosts-count .label {
            font-size: 1.2em;
            opacity: 0.9;
        }
        .ip-range {
            background: #e8f4fc;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin: 20px 0;
            border: 2px dashed #3498db;
        }
        .ip-range .range {
            font-family: 'Courier New', monospace;
            font-size: 1.5em;
            font-weight: bold;
            color: #2c3e50;
            margin: 10px 0;
        }
        .loading {
            text-align: center;
            padding: 40px;
            display: none;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #3498db;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .error {
            background: #ffeaea;
            color: #d63031;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 5px solid #d63031;
            display: none;
        }
        footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid #dee2e6;
            margin-top: 30px;
        }
        .binary-info {
            background: #2c3e50;
            color: white;
            padding: 15px;
            border-radius: 8px;
            margin-top: 20px;
            font-family: 'Courier New', monospace;
            font-size: 14px;
            overflow-x: auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>IP Calculator</h1>
            <p>Расчет подсетей IPv4</p>
        </header>
        
        <div class="input-section">
            <div class="input-row">
                <div class="input-group">
                    <label for="ip-address">IP адрес сети:</label>
                    <input type="text" id="ip-address" placeholder="192.168.1.0" value="192.168.1.0">
                </div>
                
                <div class="input-group">
                    <label for="mask">Маска подсети:</label>
                    <select id="mask">
                        <option value="32">/32 (255.255.255.255)</option>
                        <option value="31">/31 (255.255.255.254)</option>
                        <option value="30">/30 (255.255.255.252)</option>
                        <option value="29">/29 (255.255.255.248)</option>
                        <option value="28">/28 (255.255.255.240)</option>
                        <option value="27">/27 (255.255.255.224)</option>
                        <option value="26">/26 (255.255.255.192)</option>
                        <option value="25">/25 (255.255.255.128)</option>
                        <option value="24" selected>/24 (255.255.255.0)</option>
                        <option value="23">/23 (255.255.254.0)</option>
                        <option value="22">/22 (255.255.252.0)</option>
                        <option value="21">/21 (255.255.248.0)</option>
                        <option value="20">/20 (255.255.240.0)</option>
                        <option value="19">/19 (255.255.224.0)</option>
                        <option value="18">/18 (255.255.192.0)</option>
                        <option value="17">/17 (255.255.128.0)</option>
                        <option value="16">/16 (255.255.0.0)</option>
                        <option value="15">/15 (255.254.0.0)</option>
                        <option value="14">/14 (255.252.0.0)</option>
                        <option value="13">/13 (255.248.0.0)</option>
                        <option value="12">/12 (255.240.0.0)</option>
                        <option value="11">/11 (255.224.0.0)</option>
                        <option value="10">/10 (255.192.0.0)</option>
                        <option value="9">/9 (255.128.0.0)</option>
                        <option value="8">/8 (255.0.0.0)</option>
                    </select>
                </div>
            </div>
            
            <button class="btn-calculate" onclick="calculate()">РАССЧИТАТЬ</button>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Выполняется расчет...</p>
            </div>
            
            <div class="error" id="error"></div>
        </div>
        
        <div class="results-section" id="results" style="display: none;">
            <div class="results-header">
                <h2 id="network-title">Результаты расчета</h2>
                <div class="network-type" id="network-type">Частная сеть</div>
            </div>
            
            <div class="hosts-count" id="hosts-count">
                <div class="label">Доступных хостов</div>
                <div class="number" id="hosts-number">254</div>
                <div class="label">из <span id="total-addresses">256</span> адресов</div>
            </div>
            
            <div class="ip-range" id="ip-range">
                <div>Диапазон адресов хостов:</div>
                <div class="range" id="host-range">192.168.1.1 - 192.168.1.254</div>
                <div>Broadcast: <span id="broadcast-addr">192.168.1.255</span></div>
            </div>
            
            <div class="results-grid">
                <div class="result-card">
                    <h3>Основная информация</h3>
                    <div class="result-item">
                        <span class="result-label">Сеть:</span>
                        <span class="result-value" id="network-cidr">192.168.1.0/24</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Адрес сети:</span>
                        <span class="result-value" id="network-address">192.168.1.0</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Маска подсети:</span>
                        <span class="result-value" id="netmask">255.255.255.0</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Префикс (CIDR):</span>
                        <span class="result-value" id="prefix">/24</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Wildcard маска:</span>
                        <span class="result-value" id="wildcard">0.0.0.255</span>
                    </div>
                </div>
                
                <div class="result-card">
                    <h3>Адресация</h3>
                    <div class="result-item">
                        <span class="result-label">Первый хост:</span>
                        <span class="result-value" id="first-host">192.168.1.1</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Последний хост:</span>
                        <span class="result-value" id="last-host">192.168.1.254</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Broadcast:</span>
                        <span class="result-value" id="broadcast">192.168.1.255</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Всего адресов:</span>
                        <span class="result-value" id="total-addresses-num">256</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Доступных хостов:</span>
                        <span class="result-value" id="available-hosts">254</span>
                    </div>
                </div>
                
                <div class="result-card">
                    <h3>Класс и тип</h3>
                    <div class="result-item">
                        <span class="result-label">Класс сети:</span>
                        <span class="result-value" id="ip-class">C</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Тип сети:</span>
                        <span class="result-value" id="network-type-detailed">Частная (Private)</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Multicast:</span>
                        <span class="result-value" id="is-multicast">Нет</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Reserved:</span>
                        <span class="result-value" id="is-reserved">Нет</span>
                    </div>
                    <div class="result-item">
                        <span class="result-label">Loopback:</span>
                        <span class="result-value" id="is-loopback">Нет</span>
                    </div>
                </div>
            </div>
            
            <div class="binary-info" id="binary-info" style="display: none;">
                <div style="margin-bottom: 10px;">Двоичное представление маски:</div>
                <div id="binary-mask">11111111.11111111.11111111.00000000</div>
            </div>
        </div>
        
        <footer>
            <p>IP Calculator v1.0 | Только IPv4 | Debian Linux</p>
            <p id="server-status">Статус: <span style="color: #27ae60; font-weight: bold;">✓ Активен</span></p>
        </footer>
    </div>

    <script>
        function showLoading() {
            document.getElementById('loading').style.display = 'block';
            hideError();
        }
        
        function hideLoading() {
            document.getElementById('loading').style.display = 'none';
        }
        
        function showError(message) {
            const errorDiv = document.getElementById('error');
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
            document.getElementById('results').style.display = 'none';
        }
        
        function hideError() {
            document.getElementById('error').style.display = 'none';
        }
        
        function calculate() {
            const ip = document.getElementById('ip-address').value.trim();
            const prefix = document.getElementById('mask').value;
            
            if (!ip) {
                showError('Введите IP-адрес сети');
                return;
            }
            
            // Проверка формата IP
            const ipPattern = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/;
            if (!ipPattern.test(ip)) {
                showError('Неверный формат IP-адреса. Используйте формат: 192.168.1.0');
                return;
            }
            
            // Проверка диапазона октетов
            const octets = ip.split('.');
            for (let i = 0; i < 4; i++) {
                const octet = parseInt(octets[i]);
                if (isNaN(octet) || octet < 0 || octet > 255) {
                    showError(`Неверное значение октета: ${octets[i]}. Допустимый диапазон: 0-255`);
                    return;
                }
            }
            
            const network = ip + '/' + prefix;
            
            showLoading();
            
            fetch('/api/calculate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ network: network })
            })
            .then(response => response.json())
            .then(data => {
                hideLoading();
                
                if (data.status === 'error') {
                    showError(data.message);
                    return;
                }
                
                displayResults(data);
            })
            .catch(error => {
                hideLoading();
                showError('Ошибка сети: ' + error.message);
            });
        }
        
        function displayResults(data) {
            // Показать блок результатов
            document.getElementById('results').style.display = 'block';
            
            // Обновить заголовок
            document.getElementById('network-title').textContent = 'Результаты расчета ' + data.network;
            document.getElementById('network-cidr').textContent = data.network;
            
            // Тип сети
            const typeElement = document.getElementById('network-type');
            const typeDetailElement = document.getElementById('network-type-detailed');
            if (data.is_private) {
                typeElement.textContent = 'Частная сеть';
                typeElement.style.background = '#3498db';
                typeDetailElement.textContent = 'Частная (Private)';
            } else if (data.is_global) {
                typeElement.textContent = 'Публичная сеть';
                typeElement.style.background = '#e74c3c';
                typeDetailElement.textContent = 'Публичная (Public)';
            } else {
                typeElement.textContent = 'Специальная';
                typeElement.style.background = '#f39c12';
                typeDetailElement.textContent = 'Специальная';
            }
            
            // Основная информация
            document.getElementById('network-address').textContent = data.network_address;
            document.getElementById('netmask').textContent = data.netmask;
            document.getElementById('prefix').textContent = '/' + data.prefix;
            document.getElementById('wildcard').textContent = data.wildcard;
            
            // Адресация
            document.getElementById('first-host').textContent = data.first_host;
            document.getElementById('last-host').textContent = data.last_host;
            document.getElementById('broadcast').textContent = data.broadcast;
            document.getElementById('total-addresses-num').textContent = data.total_addresses.toLocaleString();
            document.getElementById('available-hosts').textContent = data.total_hosts.toLocaleString();
            
            // Класс и тип
            document.getElementById('ip-class').textContent = data.ip_class;
            document.getElementById('is-multicast').textContent = data.is_multicast ? 'Да' : 'Нет';
            document.getElementById('is-reserved').textContent = data.is_reserved ? 'Да' : 'Нет';
            document.getElementById('is-loopback').textContent = data.is_loopback ? 'Да' : 'Нет';
            
            // Обновить блоки с выделенной информацией
            document.getElementById('hosts-number').textContent = data.total_hosts.toLocaleString();
            document.getElementById('total-addresses').textContent = data.total_addresses.toLocaleString();
            document.getElementById('host-range').textContent = data.first_host + ' - ' + data.last_host;
            document.getElementById('broadcast-addr').textContent = data.broadcast;
            
            // Показать двоичное представление если маска не /32
            const binaryInfo = document.getElementById('binary-info');
            if (data.binary_netmask) {
                document.getElementById('binary-mask').textContent = data.binary_netmask;
                binaryInfo.style.display = 'block';
            } else {
                binaryInfo.style.display = 'none';
            }
        }
        
        // Рассчитать при загрузке страницы
        window.onload = function() {
            calculate();
        };
        
        // Добавляем возможность нажимать Enter в поле IP
        document.getElementById('ip-address').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                calculate();
            }
        });
    </script>
</body>
</html>'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    data = request.get_json()
    if not data or 'network' not in data:
        return jsonify({'status': 'error', 'message': 'Не указана сеть для расчета'})
    
    try:
        network = ipaddress.ip_network(data['network'], strict=False)
        
        # Получить класс IP
        def get_ip_class(ip_address):
            first_octet = int(ip_address.split('.')[0])
            if first_octet <= 127:
                return 'A'
            elif first_octet <= 191:
                return 'B'
            elif first_octet <= 223:
                return 'C'
            elif first_octet <= 239:
                return 'D (Multicast)'
            else:
                return 'E (Experimental)'
        
        # Конвертировать IP в двоичный формат
        def to_binary(ip_address):
            octets = ip_address.split('.')
            return '.'.join([format(int(octet), '08b') for octet in octets])
        
        result = {
            'status': 'success',
            'input': data['network'],
            'network': str(network),
            'netmask': str(network.netmask),
            'wildcard': str(network.hostmask),
            'prefix': network.prefixlen,
            'network_address': str(network.network_address),
            'broadcast': str(network.broadcast_address),
            'first_host': str(network.network_address + 1) if network.prefixlen <= 30 else str(network.network_address),
            'last_host': str(network.broadcast_address - 1) if network.prefixlen <= 30 else str(network.network_address),
            'total_hosts': network.num_addresses - 2 if network.prefixlen <= 30 else 0,
            'total_addresses': network.num_addresses,
            'is_private': network.is_private,
            'is_global': not network.is_private and not network.is_reserved and not network.is_multicast,
            'is_multicast': network.is_multicast,
            'is_reserved': network.is_reserved,
            'is_loopback': network.is_loopback,
            'ip_class': get_ip_class(str(network.network_address)),
            'binary_netmask': to_binary(str(network.netmask)) if network.prefixlen < 32 else None,
        }
        
        return jsonify(result)
        
    except ValueError as e:
        error_msg = str(e)
        if 'has host bits set' in error_msg:
            return jsonify({'status': 'error', 'message': 'Ошибка: В адресе сети указаны биты хоста. Убедитесь, что адрес сети корректен (например, 192.168.1.0 вместо 192.168.1.1)'})
        return jsonify({'status': 'error', 'message': f'Ошибка: {error_msg}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Неизвестная ошибка: {str(e)}'})

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'service': 'ip-calculator',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    })

if __name__ == '__main__':
    print("=" * 60)
    print("IP Calculator - Расчет подсетей IPv4")
    print("=" * 60)
    print("Сервер запущен: http://localhost:5000")
    print("=" * 60)
    print("Инструкция:")
    print("1. Введите IP адрес сети (например: 192.168.1.0)")
    print("2. Выберите маску подсети из списка")
    print("3. Нажмите кнопку 'РАССЧИТАТЬ'")
    print("=" * 60)
    print("Health check доступен по: http://localhost:5000/health")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)
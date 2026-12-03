"""Print the same JFK scenario shown in the website demo."""
import json
from pathlib import Path
from algorithms import POLICIES
from algorithms.common import metrics

if __name__ == '__main__':
    path = Path(__file__).parent / 'data/nyc-flights.json'
    flights = json.loads(path.read_text(encoding='utf-8'))
    selected = [j for j in flights if j['origin'] == 'JFK' and j['date'] == '2024-01-10']
    print(f'JFK, January 10, 2024: {len(selected)} flights, 4 simulated slots')
    for name, algorithm in POLICIES.items():
        print(name, json.dumps(metrics(algorithm(selected, 4)), indent=2))

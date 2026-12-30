import json,os;W={int(k):v for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'words.json'))).items()}  # word start times per take

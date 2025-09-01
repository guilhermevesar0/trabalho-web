import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import requests
from flask import current_app

data = {
    'artist': ['Radiohead', 'The Beatles', 'Pink Floyd', 'Led Zeppelin', 'Nirvana', 'Red Hot Chili Peppers', 'Daft Punk', 'The Strokes', 'Arctic Monkeys', 'Queen'],
    'genres': ['alternative rock art rock', 'rock pop psychedelic', 'progressive rock psychedelic rock', 'hard rock blues rock', 'grunge alternative rock', 'funk rock alternative rock', 'electronic house', 'indie rock garage rock', 'indie rock post-punk revival', 'rock hard rock']
}
df = pd.DataFrame(data)

tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(df['genres'])
cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)
indices = pd.Series(df.index, index=df['artist']).drop_duplicates()

def get_lastfm_top_artists(username, limit=10):
    api_key = current_app.config['LASTFM_API_KEY']
    url = f'http://ws.audioscrobbler.com/2.0/?method=user.gettopartists&user={username}&api_key={api_key}&format=json&limit={limit}'
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if 'topartists' not in data or not data['topartists']['artist']:
            raise ValueError("Nenhum artista encontrado para este usuário.")
            
        return [artist['name'] for artist in data['topartists']['artist']]
    except requests.exceptions.RequestException as e:
        raise ConnectionError(f"Erro ao se conectar com a API do Last.fm: {e}")
    except (KeyError, ValueError) as e:
        raise ValueError(f"Formato de resposta inesperado da API ou usuário sem dados: {e}")


def get_recommendations_for_artist(artist_title, cosine_sim=cosine_sim):
    if artist_title not in indices:
        return []
    
    idx = indices[artist_title]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:4] # Pega os 3 mais similares
    
    artist_indices = [i[0] for i in sim_scores]
    return df['artist'].iloc[artist_indices].tolist()

def get_recommendations(username):
    top_artists = get_lastfm_top_artists(username)
    
    all_recs = set()
    for artist in top_artists:
        recs = get_recommendations_for_artist(artist)
        for rec in recs:
            if rec not in top_artists:
                all_recs.add(rec)
    
    if not all_recs:
        raise ValueError("Não foi possível gerar recomendações com base nos seus artistas mais ouvidos. Tente ouvir mais músicas!")

    return list(all_recs)
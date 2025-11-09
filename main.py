import pandas as pd
import glob
import os
import re
from collections import Counter
from functools import reduce

BASE_DIR = "data"
OUTPUT_DIR = "output"
NEW_DATA_DIR = os.path.join(OUTPUT_DIR, "csvs_new_data")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(NEW_DATA_DIR, exist_ok=True)

CSV_FILES = glob.glob(os.path.join(BASE_DIR, "*.csv"))

RATINGS = {
    "G", "PG", "PG-13", "R", "NC-17",
    "TV-Y", "TV-Y7", "TV-Y7-FV", "TV-G", "TV-PG", "TV-14", "TV-MA",
    "V", "S", "L", "D",
    "All Ages", "7+", "13+", "16+", "18+", "All", "ALL",
    "U", "PG", "12A", "12", "15", "18", "R18",
    "★☆☆☆☆", "★★☆☆☆", "★★★☆☆", "★★★★☆", "★★★★★",
    "0%", "10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%", "100%"
}


STOPWORDS = {
    "able", "about", "above", "abroad", "according", "accordingly", "across", "actually",
    "adj", "after", "afterwards", "again", "against", "ago", "ahead", "ain't", "all",
    "allow", "allows", "almost", "alone", "along", "alongside", "already", "also",
    "although", "always", "am", "amid", "amidst", "among", "amongst", "an", "and",
    "another", "any", "anybody", "anyhow", "anyone", "anything", "anyway", "anyways",
    "anywhere", "apart", "appear", "appreciate", "appropriate", "are", "aren't", "around",
    "as", "a's", "aside", "ask", "asking", "associated", "at", "available", "away",
    "awfully", "back", "backward", "backwards", "be", "became", "because", "become",
    "becomes", "becoming", "been", "before", "beforehand", "begin", "behind", "being",
    "believe", "below", "beside", "besides", "best", "better", "between", "beyond",
    "both", "brief", "but", "by", "came", "can", "cannot", "cant", "can't", "caption",
    "cause", "causes", "certain", "certainly", "changes", "clearly", "c'mon", "co", "co.",
    "com", "come", "comes", "concerning", "consequently", "consider", "considering",
    "contain", "containing", "contains", "corresponding", "could", "couldn't", "course",
    "c's", "currently", "dare", "daren't", "definitely", "described", "despite", "did",
    "didn't", "different", "directly", "do", "does", "doesn't", "doing", "done", "don't",
    "down", "downwards", "during", "each", "edu", "eg", "eight", "eighty", "either",
    "else", "elsewhere", "end", "ending", "enough", "entirely", "especially", "et",
    "etc", "even", "ever", "evermore", "every", "everybody", "everyone", "everything",
    "everywhere", "ex", "exactly", "example", "except", "fairly", "far", "farther",
    "few", "fewer", "fifth", "first", "five", "followed", "following", "follows", "for",
    "forever", "former", "formerly", "forth", "forward", "found", "four", "from",
    "further", "furthermore", "get", "gets", "getting", "given", "gives", "go", "goes",
    "going", "gone", "got", "gotten", "greetings", "had", "hadn't", "half", "happens",
    "hardly", "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll",
    "hello", "help", "hence", "her", "here", "hereafter", "hereby", "herein", "here's",
    "hereupon", "hers", "herself", "he's", "hi", "him", "himself", "his", "hither",
    "hopefully", "how", "howbeit", "however", "hundred", "i'd", "ie", "if", "ignored",
    "i'll", "i'm", "immediate", "in", "inasmuch", "inc", "inc.", "indeed", "indicate",
    "indicated", "indicates", "inner", "inside", "insofar", "instead", "into", "inward",
    "is", "isn't", "it", "it'd", "it'll", "its", "it's", "itself", "i've", "just", "k",
    "keep", "keeps", "kept", "know", "known", "knows", "last", "lately", "later", "latter",
    "latterly", "least", "less", "lest", "let", "let's", "like", "liked", "likely",
    "likewise", "little", "look", "looking", "looks", "low", "lower", "ltd", "made",
    "mainly", "make", "makes", "many", "may", "maybe", "mayn't", "me", "mean", "meantime",
    "meanwhile", "merely", "might", "mightn't", "mine", "minus", "miss", "more",
    "moreover", "most", "mostly", "mr", "mrs", "much", "must", "mustn't", "my", "myself",
    "name", "namely", "nd", "near", "nearly", "necessary", "need", "needn't", "needs",
    "neither", "never", "neverf", "neverless", "nevertheless", "new", "next", "nine",
    "ninety", "no", "nobody", "non", "none", "nonetheless", "noone", "no-one", "nor",
    "normally", "not", "nothing", "notwithstanding", "novel", "now", "nowhere", "obviously",
    "of", "off", "often", "oh", "ok", "okay", "old", "on", "once", "one", "ones", "one's",
    "only", "onto", "opposite", "or", "other", "others", "otherwise", "ought", "oughtn't",
    "our", "ours", "ourselves", "out", "outside", "over", "overall", "own", "particular",
    "particularly", "past", "per", "perhaps", "placed", "please", "plus", "possible",
    "presumably", "probably", "provided", "provides", "que", "quite", "qv", "rather", "rd",
    "re", "really", "reasonably", "recent", "recently", "regarding", "regardless",
    "regards", "relatively", "respectively", "right", "round", "said", "same", "saw",
    "say", "saying", "says", "second", "secondly", "see", "seeing", "seem", "seemed",
    "seeming", "seems", "seen", "self", "selves", "sensible", "sent", "serious", "seriously",
    "seven", "several", "shall", "shan't", "she", "she'd", "she'll", "she's", "should",
    "shouldn't", "since", "six", "so", "some", "somebody", "someday", "somehow", "someone",
    "something", "sometime", "sometimes", "somewhat", "somewhere", "soon", "sorry",
    "specified", "specify", "specifying", "still", "sub", "such", "sup", "sure", "take",
    "taken", "taking", "tell", "tends", "th", "than", "thank", "thanks", "thanx", "that",
    "that'll", "thats", "that's", "that've", "the", "their", "theirs", "them", "themselves",
    "then", "thence", "there", "thereafter", "thereby", "there'd", "therefore", "therein",
    "there'll", "there're", "theres", "there's", "thereupon", "there've", "these", "they",
    "they'd", "they'll", "they're", "they've", "thing", "things", "think", "third", "thirty",
    "this", "thorough", "thoroughly", "those", "though", "three", "through", "throughout",
    "thru", "thus", "till", "to", "together", "too", "took", "toward", "towards", "tried",
    "tries", "truly", "try", "trying", "t's", "twice", "two", "un", "under", "underneath",
    "undoing", "unfortunately", "unless", "unlike", "unlikely", "until", "unto", "up",
    "upon", "upwards", "us", "use", "used", "useful", "uses", "using", "usually", "v",
    "value", "various", "versus", "very", "via", "viz", "vs", "want", "wants", "was",
    "wasn't", "way", "we", "we'd", "welcome", "well", "we'll", "went", "were", "we're",
    "weren't", "we've", "what", "whatever", "what'll", "what's", "what've", "when", "whence",
    "whenever", "where", "whereafter", "whereas", "whereby", "wherein", "where's",
    "whereupon", "wherever", "whether", "which", "whichever", "while", "whilst", "whither",
    "who", "who'd", "whoever", "whole", "who'll", "whom", "whomever", "who's", "whose",
    "why", "will", "willing", "wish", "with", "within", "without", "wonder", "won't",
    "would", "wouldn't", "yes", "yet", "you", "you'd", "you'll", "your", "you're", "yours",
    "yourself", "yourselves", "you've", "zero", "a", "an", "i", "la", "el",
    "international", "series", "serie", "movie", "movies", "docuseries", "de", "tv", "show", "min", "season", "seasons", "unrated"
}

def clean_text(text, is_duration=False):
    if pd.isna(text):
        return ""
    if is_duration:
        return extract_numeric_duration(text)
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    words = text.split()
    words = [word for word in words if word not in STOPWORDS and len(word) > 2]
    return ' '.join(words)

def extract_numeric_duration(duration):
    if pd.isna(duration):
        return ""
    duration_str = str(duration)
    numbers = re.findall(r'\d+', duration_str)
    return numbers[0] if numbers else ""

def get_top_terms(df, columns, top_n=10):
    all_terms = []
    for column in columns:
        for text in df[column].dropna():
            is_duration = (column == "duration")
            cleaned_text = clean_text(text, is_duration)
            if is_duration and cleaned_text:
                all_terms.append(cleaned_text)
            elif not is_duration and cleaned_text:
                all_terms.extend(cleaned_text.split())
    term_counts = Counter(all_terms)
    return dict(term_counts.most_common(top_n))


def create_score_map(terms_dict):
    scores = {}
    for i, (term, freq) in enumerate(terms_dict.items(), 1):
        base_score = 10 - i
        final_score = base_score

        if i <= 5:
            final_score = final_score * 2

        scores[term] = final_score
    return scores

def calc_text_score(text, score_dict, is_duration=False, is_rating=False):
    if pd.isna(text) or not score_dict:
        return 0

    cleaned_text = clean_text(text, is_duration)
    if not cleaned_text:
        return 0

    if is_rating:
        rating_value = str(text).strip()
        if rating_value not in RATINGS:
            return 0

    if is_duration:
        return score_dict.get(cleaned_text, 0)
    else:
        score = 0
        words = cleaned_text.split()
        for word in words:
            if word in score_dict:
                score += score_dict[word]
        return score


def calc_success(df, type_name, score_maps):
    points = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]

    max_total_points = 10 + 10 + (reduce(lambda x, y: x + y, points) * 3)

    title_scores, desc_scores, rating_scores, listed_in_scores, duration_scores = [], [], [], [], []
    total_scores, success_rates = [], []

    for _, row in df.iterrows():
        title_score = calc_text_score(row.get("title", ""), score_maps.get(f"{type_name}_title", {}))
        desc_score = calc_text_score(row.get("description", ""), score_maps.get(f"{type_name}_description", {}))

        rating_value = row.get("rating", "")
        if pd.isna(rating_value) or str(rating_value).strip().lower() in ["unrated", "", "none"]:
            rating_score = 0
        else:
            rating_score = calc_text_score(rating_value, score_maps.get(f"{type_name}_rating", {}), is_rating=True)

        listed_in_score = calc_text_score(row.get("listed_in", ""), score_maps.get(f"{type_name}_listed_in", {}))
        duration_score = calc_text_score(row.get("duration", ""), score_maps.get(f"{type_name}_duration", {}),
                                         is_duration=True)

        best_other_score = max(rating_score, listed_in_score, duration_score)
        total_score = title_score + desc_score + best_other_score
        success_percentage = (total_score / max_total_points) * 100 if max_total_points > 0 else 0
        success_percentage = min(success_percentage, 100)

        title_scores.append(title_score)
        desc_scores.append(desc_score)
        rating_scores.append(rating_score)
        listed_in_scores.append(listed_in_score)
        duration_scores.append(duration_score)
        total_scores.append(total_score)
        success_rates.append(success_percentage)

    df["title_points"] = title_scores
    df["description_points"] = desc_scores
    df["rating_points"] = rating_scores
    df["listed_in_points"] = listed_in_scores
    df["duration_points"] = duration_scores
    df["total_points"] = total_scores
    df["max_points"] = max_total_points
    df["success_rate"] = success_rates

    return df


def create_optimized_content(score_maps, content_type):
    import random

    title_terms = list(score_maps.get(f"{content_type}_title", {}).items())
    desc_terms = list(score_maps.get(f"{content_type}_description", {}).items())
    rating_terms = list(score_maps.get(f"{content_type}_rating", {}).items())
    listed_in_terms = list(score_maps.get(f"{content_type}_listed_in", {}).items())
    duration_terms = list(score_maps.get(f"{content_type}_duration", {}).items())

    def get_varied_combination(terms, min_count, max_count, top_range=8):
        if not terms:
            return []

        top_terms = terms[:top_range]

        count = random.randint(min_count, max_count)

        if len(top_terms) >= 3:
            required_count = random.randint(1, 2)
            required = random.sample(top_terms[:3], required_count)

            remaining_count = count - required_count
            if remaining_count > 0 and len(top_terms) > 3:
                optional = random.sample(top_terms[3:], min(remaining_count, len(top_terms[3:])))
                selected = required + optional
            else:
                selected = required
        else:
            selected = random.sample(top_terms, min(count, len(top_terms)))

        return [term for term, score in selected]

    if rating_terms:
        if random.random() < 0.8:
            rating_choice = random.choice([term for term, score in rating_terms[:3]])
        else:
            rating_choice = random.choice([term for term, score in rating_terms[3:6]]) if len(
                rating_terms) > 3 else random.choice([term for term, score in rating_terms[:3]])
    else:
        rating_choice = "PG" if content_type == "movie" else "TV-PG"

    if duration_terms:
        if random.random() < 0.7:
            duration_choice = random.choice([term for term, score in duration_terms[:3]])
        else:
            duration_choice = random.choice([term for term, score in duration_terms[3:6]]) if len(
                duration_terms) > 3 else random.choice([term for term, score in duration_terms[:3]])
    else:
        duration_choice = "120" if content_type == "movie" else "1"

    desc_combo = get_varied_combination(desc_terms, 4, 7, top_range=10)

    title_combo = get_varied_combination(title_terms, 2, 4, top_range=8)

    listed_in_combo = get_varied_combination(listed_in_terms, 2, 4, top_range=6)

    if not title_combo:
        title_combo = ["Epic", "Adventure", "Journey"] if content_type == "movie" else ["Mystery", "Series",
                                                                                        "Chronicles"]

    if not desc_combo:
        desc_combo = ["thrilling", "adventure", "exciting", "journey", "heroic"]

    if not listed_in_combo:
        listed_in_combo = ["Adventure", "Family", "Action"]

    if content_type == "movie":
        title_suffix = random.choice(["Adventure", "Quest", "Journey", "Odyssey", "Expedition"])
        title = " ".join(title_combo).title() + " " + title_suffix
        description = f"An epic story featuring {', '.join(desc_combo)} in an unforgettable {title_suffix.lower()} full of excitement and wonder."
        rating = rating_choice
        listed_in = ", ".join(listed_in_combo)
        duration = f"{duration_choice} min"
    else:
        title_suffix = random.choice(["Chronicles", "Series", "Saga", "Adventures", "Mysteries"])
        title = " ".join(title_combo).title() + " " + title_suffix
        description = f"A compelling series about {', '.join(desc_combo)} with captivating stories and memorable characters."
        rating = rating_choice
        listed_in = ", ".join(listed_in_combo)
        duration = f"{duration_choice} Season{'' if duration_choice == '1' else 's'}"

    new_content = {
        "show_id": f"s{int(pd.Timestamp.now().timestamp())}",
        "type": "Movie" if content_type == "movie" else "TV Show",
        "title": title,
        "description": description,
        "rating": rating,
        "listed_in": listed_in,
        "duration": duration,
        "title_points": 0,
        "description_points": 0,
        "rating_points": 0,
        "listed_in_points": 0,
        "duration_points": 0,
        "total_points": 0,
        "max_points": 0,
        "success_rate": 0
    }

    return new_content

def create_optimized_content(score_maps, content_type):
    title_terms = list(score_maps.get(f"{content_type}_title", {}).keys())[:3]
    desc_terms = list(score_maps.get(f"{content_type}_description", {}).keys())[:5]
    rating_terms = list(score_maps.get(f"{content_type}_rating", {}).keys())[:2]
    listed_in_terms = list(score_maps.get(f"{content_type}_listed_in", {}).keys())[:3]
    duration_terms = list(score_maps.get(f"{content_type}_duration", {}).keys())[:2]

    if content_type == "movie":
        title = " ".join(title_terms).title() + " Adventure"
        description = f"An exciting journey featuring {', '.join(desc_terms)} in a thrilling adventure that will keep you on the edge of your seat."
        rating = rating_terms[0] if rating_terms else "PG"
        listed_in = ", ".join(listed_in_terms)
        duration = f"{duration_terms[0] if duration_terms else '120'} min"
    else:
        title = " ".join(title_terms).title() + " Chronicles"
        description = f"A captivating series exploring {', '.join(desc_terms)} through amazing stories and unforgettable characters."
        rating = rating_terms[0] if rating_terms else "TV-PG"
        listed_in = ", ".join(listed_in_terms)
        duration = f"{duration_terms[0] if duration_terms else '1'} Season"

    new_content = {
        "show_id": f"s{int(pd.Timestamp.now().timestamp())}",
        "type": "Movie" if content_type == "movie" else "TV Show",
        "title": title,
        "description": description,
        "rating": rating,
        "listed_in": listed_in,
        "duration": duration
    }

    return new_content

for csv_path in CSV_FILES:
    df = pd.read_csv(csv_path)
    filename = os.path.basename(csv_path).split(".")[0]

    if "movie" in filename.lower():
        type_name = "movie"
    elif "tv" in filename.lower() or "show" in filename.lower():
        type_name = "tv_show"
    else:
        if 'TV Show' in df['type'].values:
            type_name = "tv_show"
        else:
            type_name = "movie"

    movies_df = df[df['type'] == 'Movie'].copy()
    tv_shows_df = df[df['type'] == 'TV Show'].copy()

    score_maps = {}

    if not movies_df.empty:
        score_maps["movie_title"] = create_score_map(get_top_terms(movies_df, ["title"]))
        score_maps["movie_description"] = create_score_map(get_top_terms(movies_df, ["description"]))
        score_maps["movie_rating"] = create_score_map(get_top_terms(movies_df, ["rating"]))
        score_maps["movie_listed_in"] = create_score_map(get_top_terms(movies_df, ["listed_in"]))
        score_maps["movie_duration"] = create_score_map(get_top_terms(movies_df, ["duration"]))

    if not tv_shows_df.empty:
        score_maps["tv_show_title"] = create_score_map(get_top_terms(tv_shows_df, ["title"]))
        score_maps["tv_show_description"] = create_score_map(get_top_terms(tv_shows_df, ["description"]))
        score_maps["tv_show_rating"] = create_score_map(get_top_terms(tv_shows_df, ["rating"]))
        score_maps["tv_show_listed_in"] = create_score_map(get_top_terms(tv_shows_df, ["listed_in"]))
        score_maps["tv_show_duration"] = create_score_map(get_top_terms(tv_shows_df, ["duration"]))

    final_results = []

    if not movies_df.empty:
        movies_result = calc_success(movies_df, "movie", score_maps)
        final_results.append(movies_result)

    if not tv_shows_df.empty:
        tv_shows_result = calc_success(tv_shows_df, "tv_show", score_maps)
        final_results.append(tv_shows_result)

    if final_results:
        final_df = pd.concat(final_results, ignore_index=True)
    else:
        final_df = pd.DataFrame()

    new_contents = []
    new_data_records = []

    if not movies_df.empty:
        new_movie = create_optimized_content(score_maps, "movie")
        movie_test_df = pd.DataFrame([new_movie])
        new_movie_scored = calc_success(movie_test_df, "movie", score_maps)
        new_contents.append(new_movie_scored)

        scored_movie_data = new_movie_scored.iloc[0].to_dict()
        new_data_records.append(scored_movie_data)
        print(f"Filme criado: {new_movie['title']} - Sucesso: {scored_movie_data['success_rate']:.1f}%")

    if not tv_shows_df.empty:
        new_tv_show = create_optimized_content(score_maps, "tv_show")
        tv_test_df = pd.DataFrame([new_tv_show])
        new_tv_scored = calc_success(tv_test_df, "tv_show", score_maps)
        new_contents.append(new_tv_scored)

        scored_tv_data = new_tv_scored.iloc[0].to_dict()
        new_data_records.append(scored_tv_data)
        print(f"Série criada: {new_tv_show['title']} - Sucesso: {scored_tv_data['success_rate']:.1f}%")

    if new_contents:
        new_contents_df = pd.concat(new_contents, ignore_index=True)
        if not final_df.empty:
            final_df = pd.concat([final_df, new_contents_df], ignore_index=True)
        else:
            final_df = new_contents_df

        if new_data_records:
            new_data_df = pd.DataFrame(new_data_records)
            new_data_path = os.path.join(NEW_DATA_DIR, f"{filename}_new_content.csv")
            new_data_df.to_csv(new_data_path, index=False)

    if not final_df.empty:
        output_path = os.path.join(OUTPUT_DIR, f"{filename}_result.csv")
        final_df.to_csv(output_path, index=False)
        print(f"Salvo em: {output_path}")
    else:
        print(f"Não salvou nada {filename}")
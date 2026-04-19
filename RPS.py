# import random


def player_quincy(prev_play, opponent_history=[]):
    seq = ["R", "R", "P", "P", "S"]

    # record opponent history
    opponent_history.append(prev_play)

    # Take the first few steps casually and accumulate information.
    if len(opponent_history) <= 5:
        return "R"

    # Remove the first empty input
    history = [x for x in opponent_history if x in ["R", "P", "S"]]

    def predict_with_shift(shift):
        score = 0
        for i in range(len(history)):
            predicted = seq[(i + shift) % 5]
            if predicted == history[i]:
                score += 1
        return score

    # Find the best phase shift
    best_shift = 0
    best_score = -1

    for shift in range(5):
        s = predict_with_shift(shift)
        if s > best_score:
            best_score = s
            best_shift = shift

    # Predict what quincy will produce next
    t = len(history)
    predicted = seq[(t + best_shift) % 5]

    # counter move
    counter = {"R": "P", "P": "S", "S": "R"}
    return counter[predicted]

def player_mrugesh(prev_play, opponent_history=[], my_history=[]):
    opponent_history.append(prev_play)

    if not prev_play:
        move = "R"
        my_history.append(move)
        return move

    # Analyze MY last 10 moves — same view mrugesh has
    my_last_ten = [m for m in my_history[-10:] if m]

    if not my_last_ten:
        move = "R"
        my_history.append(move)
        return move

    most_frequent = max(set(my_last_ten), key=my_last_ten.count)
    ideal_response = {'P': 'S', 'R': 'P', 'S': 'R'}

    # Predict mrugesh's move, then counter it
    mrugesh_will_play = ideal_response[most_frequent]
    move = ideal_response[mrugesh_will_play]
    my_history.append(move)
    return move

def player_kris(prev_play, opponent_history=[], my_history=[]):
    opponent_history.append(prev_play)

    ideal_response = {'P': 'S', 'R': 'P', 'S': 'R'}

    # First move — kris has nothing to react to yet
    if not my_history:
        move = "R"
        my_history.append(move)
        return move

    # Kris will counter my last move — so counter that
    kris_will_play = ideal_response[my_history[-1]]
    move = ideal_response[kris_will_play]
    my_history.append(move)
    return move

def player_abbey(prev_play, opponent_history=[], my_history=[],
           play_order=[{"RR":0,"RP":0,"RS":0,"PR":0,"PP":0,
                        "PS":0,"SR":0,"SP":0,"SS":0}]):

    ideal_response = {'P': 'S', 'R': 'P', 'S': 'R'}

    if not prev_play:
        move = "R"
        my_history.append(move)
        return move

    opponent_history.append(prev_play)

    # Mirror abbey: update bigram with my last two moves
    last_two = "".join(my_history[-2:])
    if len(last_two) == 2:
        play_order[0][last_two] += 1

    # Replicate abbey's prediction logic on my history
    last_move = my_history[-1]
    potential_plays = [last_move + "R", last_move + "P", last_move + "S"]
    sub_order = {k: play_order[0][k] for k in potential_plays}
    abbey_prediction = max(sub_order, key=sub_order.get)[-1:]

    # Abbey will counter that prediction — so I counter abbey's counter
    abbey_will_play = ideal_response[abbey_prediction]
    move = ideal_response[abbey_will_play]

    my_history.append(move)
    return move



import random

counter_map = {"R": "P", "P": "S", "S": "R"}

def counter(move):
    return counter_map[move]


import random

quincy_seq = ["R", "R", "P", "P", "S"]
ideal = {'P': 'S', 'R': 'P', 'S': 'R'}

def player(prev_play,
           opponent_history=[],
           my_history=[],
           state=[{
               "locked": None,
               "score": {"quincy": 0.0, "kris": 0.0, "mrugesh": 0.0, "abbey": 0.0},
               "last_move": None,
               "last_strat": None,
               "abbey_table": {"RR":0,"RP":0,"RS":0,"PR":0,"PP":0,
                               "PS":0,"SR":0,"SP":0,"SS":0},
           }]):

    st = state[0]

    # ── 0. New game detection: Clear all status ──────────────────────────────────
    if not prev_play:
        opponent_history.clear()
        my_history.clear()
        st["locked"]     = None
        st["last_move"]  = None
        st["last_strat"] = None
        st["score"]      = {"quincy": 0.0, "kris": 0.0, "mrugesh": 0.0, "abbey": 0.0}
        st["abbey_table"]= {"RR":0,"RP":0,"RS":0,"PR":0,"PP":0,
                            "PS":0,"SR":0,"SP":0,"SS":0}

    if prev_play:
        opponent_history.append(prev_play)

    opp_n = len(opponent_history)
    my_n  = len(my_history)

    # ── 1. Update rating (including attenuation)──────────────────────────────────────
    if st["last_move"] and opp_n > 0:
        opp_last = opponent_history[-1]
        s = st["last_strat"]
        if   ideal[st["last_move"]] == opp_last: st["score"][s] -= 1.0
        elif ideal[opp_last] == st["last_move"]:  st["score"][s] += 1.0
    for k in st["score"]:
        st["score"][k] *= 0.95

    # ── 2. incremental maintenance abbey bigram table ───────────────────────────────
    if my_n >= 2:
        pair = my_history[-2] + my_history[-1]
        st["abbey_table"][pair] = st["abbey_table"].get(pair, 0) + 1

    # ── 3. Counter Calculation (pure mathematics, does not rely on sub-function state)────────────────

    def counter_quincy():
        n = len(opponent_history)
        if n == 0: return "P"
        best_shift = max(range(5),
            key=lambda s: sum(1 for i, m in enumerate(opponent_history)
                              if quincy_seq[(i+s)%5] == m))
        return ideal[quincy_seq[(n + best_shift) % 5]]

    def counter_kris():
        if not my_history: return "P"
        return ideal[ideal[my_history[-1]]]

    def counter_mrugesh():
        if not my_history: return "P"
        window = [m for m in my_history[-10:] if m]
        if not window: return "P"
        mf = max(set(window), key=window.count)
        return ideal[ideal[mf]]

    def counter_abbey():
        if not my_history: return "P"
        last = my_history[-1]
        opts = {last+x: st["abbey_table"].get(last+x, 0) for x in "RPS"}
        pred = max(opts, key=opts.get)[-1]
        return ideal[ideal[pred]]

    candidates = {
        "quincy":  counter_quincy(),
        "kris":    counter_kris(),
        "mrugesh": counter_mrugesh(),
        "abbey":   counter_abbey(),
    }

    # ── 4. confidence function ─────────────────────────────────────────────

    def quincy_conf():
        if opp_n < 5: return 0
        best = max(
            sum(1 for i, m in enumerate(opponent_history)
                if quincy_seq[(i+s)%5] == m)
            for s in range(5))
        return best / opp_n

    def kris_conf():
        pairs = min(my_n, opp_n) - 1
        if pairs < 3: return 0
        hits = sum(1 for i in range(1, pairs+1)
                   if i < opp_n and opponent_history[i] == ideal[my_history[i-1]])
        return hits / pairs

    def mrugesh_conf():
        if my_n < 8 or opp_n < 8: return 0
        hits = checks = 0
        for i in range(5, min(my_n, opp_n)):
            window = my_history[max(0, i-10):i]
            if not window: continue
            mf = max(set(window), key=window.count)
            if opponent_history[i] == ideal[mf]: hits += 1
            checks += 1
        return hits / checks if checks else 0

    def abbey_conf():
        if my_n < 8 or opp_n < 8: return 0
        table = {"RR":0,"RP":0,"RS":0,"PR":0,"PP":0,"PS":0,"SR":0,"SP":0,"SS":0}
        hits = checks = 0
        for i in range(2, min(my_n, opp_n)):
            p = my_history[i-2] + my_history[i-1]
            if p in table: table[p] += 1
            last = my_history[i-1]
            opts = {last+x: table.get(last+x, 0) for x in "RPS"}
            pred = max(opts, key=opts.get)[-1]
            if opponent_history[i] == ideal[pred]: hits += 1
            checks += 1
        return hits / checks if checks else 0

    # ── 5. Try to lock down your opponent ──────────────────────────────────────────
    if st["locked"] is None and opp_n >= 8:
        confs = {
            "quincy":  quincy_conf(),
            "kris":    kris_conf(),
            "mrugesh": mrugesh_conf(),
            "abbey":   abbey_conf(),
        }
        best, best_val = max(confs.items(), key=lambda x: x[1])
        if best_val >= 0.82:
            st["locked"] = best

    # ── 6. Choose strategy ────────────────────────────────────────────────
    if st["locked"]:
        strat = st["locked"]
    elif opp_n >= 5:
        confs = {
            "quincy":  quincy_conf(),
            "kris":    kris_conf(),
            "mrugesh": mrugesh_conf(),
            "abbey":   abbey_conf(),
        }
        combined = {k: st["score"][k] + confs[k] * 10 for k in st["score"]}
        strat = max(combined, key=combined.get)
    else:
        strat = random.choice(list(candidates.keys()))

    move = candidates[strat]
    st["last_move"]  = move
    st["last_strat"] = strat
    my_history.append(move)
    return move
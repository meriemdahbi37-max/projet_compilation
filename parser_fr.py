# =========================================================
# PROJET COMPILATION
# Groupe : DAHBI_EL_HAFI
# Implémentation : LR(0), SLR, CLR et LALR
# =========================================================

# =========================================================
# PARTIE 1 : Définition de la grammaire
# Exemple du sujet : grammaire CLR mais pas LALR
# =========================================================

axiom = 'PHRASE'
nterm = ['PHRASE','SUJET','VERBE','COMP','ARTICLE','NOM','NOMP']
empty = 'ε'

rules = [
    {'left':'PHRASE','right':['SUJET','VERBE','COMP']},
    {'left':'SUJET','right':['NOMP']},
    {'left':'SUJET','right':['ARTICLE','NOM']},
    {'left':'COMP','right':['ARTICLE','NOM']},
    {'left':'VERBE','right':['mange']},
    {'left':'VERBE','right':['aime']},
    {'left':'ARTICLE','right':['le']},
    {'left':'ARTICLE','right':['la']},
    {'left':'NOM','right':['chat']},
    {'left':'NOM','right':['table']},
    {'left':'NOMP','right':['Robert']}
]

word = ['Robert','mange','la','table','$']

print("Grammaire chargée ✅")

# =========================================================
# PARTIE 2 : Augmentation de la grammaire
# =========================================================

axiom_aug = axiom + "'"
nterm_aug = [axiom_aug] + nterm
rules_aug = [{'left': axiom_aug, 'right': [axiom]}] + rules

print("Axiome original :", axiom)
print("Axiome augmenté :", axiom_aug)

# =========================================================
# PARTIE 3 : Terminaux
# =========================================================

term = []
for r in rules_aug:
    for symb in r['right']:
        if symb not in nterm_aug and symb != empty and symb not in term:
            term.append(symb)

print("Terminaux :", term)
print("Non-terminaux :", nterm_aug)

# =========================================================
# PARTIE 4 : Fonctions d'affichage des items
# =========================================================

def print_item(item):
    rule_index, dot = item
    rule = rules_aug[rule_index]
    right = rule['right'][:]

    if len(right) == 0:
        right = ['•']
    else:
        right.insert(dot, '•')

    print(rule['left'], "->", " ".join(right))

def print_item_lr1(item):
    rule_index, dot, lookahead = item
    rule = rules_aug[rule_index]
    right = rule['right'][:]

    if len(right) == 0:
        right = ['•']
    else:
        right.insert(dot, '•')

    print(rule['left'], "->", " ".join(right), ",", lookahead)

# =========================================================
# PARTIE 5 : FIRST et FOLLOW
# =========================================================

first_symb = {}

for t in term:
    first_symb[t] = [t]

first_symb[empty] = [empty]
first_symb['$'] = ['$']

for nt in nterm_aug:
    first_symb[nt] = []

changed = True
while changed:
    changed = False

    for r in rules_aug:
        left = r['left']
        right = r['right']

        if right == []:
            if empty not in first_symb[left]:
                first_symb[left].append(empty)
                changed = True
            continue

        all_nullable = True

        for symb in right:
            for x in first_symb[symb]:
                if x != empty and x not in first_symb[left]:
                    first_symb[left].append(x)
                    changed = True

            if empty not in first_symb[symb]:
                all_nullable = False
                break

        if all_nullable:
            if empty not in first_symb[left]:
                first_symb[left].append(empty)
                changed = True

def first_sequence(seq):
    if len(seq) == 0:
        return [empty]

    result = []
    all_nullable = True

    for symb in seq:
        for x in first_symb[symb]:
            if x != empty and x not in result:
                result.append(x)

        if empty not in first_symb[symb]:
            all_nullable = False
            break

    if all_nullable and empty not in result:
        result.append(empty)

    return result

follow = {}

for nt in nterm_aug:
    follow[nt] = []

follow[axiom_aug] = ['$']

changed = True
while changed:
    changed = False

    for r in rules_aug:
        left = r['left']
        right = r['right']

        for i in range(len(right)):
            B = right[i]

            if B in nterm_aug:
                beta = right[i+1:]
                fbeta = first_sequence(beta)

                for x in fbeta:
                    if x != empty and x not in follow[B]:
                        follow[B].append(x)
                        changed = True

                if len(beta) == 0 or empty in fbeta:
                    for x in follow[left]:
                        if x not in follow[B]:
                            follow[B].append(x)
                            changed = True

print("\n===== FIRST =====")
for k, v in first_symb.items():
    print(k, ":", v)

print("\n===== FOLLOW =====")
for k, v in follow.items():
    print(k, ":", v)

# =========================================================
# PARTIE 6 : LR(0)
# =========================================================

def closure(items):
    items = set(items)
    changed = True

    while changed:
        changed = False

        for item in list(items):
            rule_index, dot = item
            rule = rules_aug[rule_index]
            right = rule['right']

            if dot < len(right):
                symbol = right[dot]

                if symbol in nterm_aug:
                    for i, r in enumerate(rules_aug):
                        if r['left'] == symbol:
                            new_item = (i, 0)
                            if new_item not in items:
                                items.add(new_item)
                                changed = True

    return items

def goto(I, X):
    moved = []

    for (rule_index, dot) in I:
        rule = rules_aug[rule_index]
        right = rule['right']

        if dot < len(right) and right[dot] == X:
            moved.append((rule_index, dot + 1))

    if len(moved) == 0:
        return set()

    return closure(moved)

print("\n===== CONSTRUCTION DES ETATS LR(0) =====")

states = []
transitions = []

I0 = closure([(0, 0)])
states.append(I0)

symbols = term + nterm_aug

i = 0
while i < len(states):
    I = states[i]

    for X in symbols:
        goto_I_X = goto(I, X)

        if goto_I_X:
            if goto_I_X not in states:
                states.append(goto_I_X)

            transitions.append((i, X, states.index(goto_I_X)))

    i += 1

for idx, state in enumerate(states):
    print(f"\nEtat I{idx} :")
    for item in state:
        print_item(item)

print("\n===== TRANSITIONS LR(0) =====")
for (src, symbol, dst) in transitions:
    print(f"I{src} -- {symbol} --> I{dst}")

# =========================================================
# PARTIE 7 : Table SLR
# =========================================================

print("\n===== TABLE SLR =====")

action = {}
goto_table = {}

for i in range(len(states)):
    action[i] = {}
    goto_table[i] = {}

    for t in term:
        action[i][t] = ""
    action[i]['$'] = ""

    for nt in nterm:
        goto_table[i][nt] = ""

for (src, symbol, dst) in transitions:
    if symbol in term:
        if action[src][symbol] != "" and action[src][symbol] != f"s{dst}":
            print(f"Conflit dans ACTION[{src}][{symbol}] : {action[src][symbol]} / s{dst}")
        else:
            action[src][symbol] = f"s{dst}"
    elif symbol in nterm:
        goto_table[src][symbol] = dst

for i, state in enumerate(states):
    for (rule_index, dot) in state:
        rule = rules_aug[rule_index]
        right = rule['right']
        left = rule['left']

        if dot == len(right):
            if left == axiom_aug:
                if action[i]['$'] != "" and action[i]['$'] != "acc":
                    print(f"Conflit dans ACTION[{i}][$] : {action[i]['$']} / acc")
                else:
                    action[i]['$'] = "acc"
            else:
                for t in follow[left]:
                    if action[i][t] != "" and action[i][t] != f"r{rule_index}":
                        print(f"Conflit dans ACTION[{i}][{t}] : {action[i][t]} / r{rule_index}")
                    else:
                        action[i][t] = f"r{rule_index}"

print("\n--- ACTION SLR ---")
for i in range(len(states)):
    print(f"I{i} : {action[i]}")

print("\n--- GOTO SLR ---")
for i in range(len(states)):
    print(f"I{i} : {goto_table[i]}")

# =========================================================
# PARTIE 8 : CLR (LR(1))
# =========================================================

def first_beta_lookahead(beta, lookahead):
    seq = beta[:]
    seq.append(lookahead)
    return first_sequence(seq)

def closure_lr1(items):
    items = set(items)
    changed = True

    while changed:
        changed = False

        for item in list(items):
            rule_index, dot, lookahead = item
            rule = rules_aug[rule_index]
            right = rule['right']

            if dot < len(right):
                B = right[dot]

                if B in nterm_aug:
                    beta = right[dot+1:]
                    looks = first_beta_lookahead(beta, lookahead)

                    for j, r in enumerate(rules_aug):
                        if r['left'] == B:
                            for b in looks:
                                if b != empty:
                                    new_item = (j, 0, b)
                                    if new_item not in items:
                                        items.add(new_item)
                                        changed = True

    return items

def goto_lr1(I, X):
    moved = []

    for (rule_index, dot, lookahead) in I:
        rule = rules_aug[rule_index]
        right = rule['right']

        if dot < len(right) and right[dot] == X:
            moved.append((rule_index, dot + 1, lookahead))

    if len(moved) == 0:
        return set()

    return closure_lr1(moved)

print("\n===== CONSTRUCTION DES ETATS CLR =====")

states_lr1 = []
transitions_lr1 = []

I0_lr1 = closure_lr1([(0, 0, '$')])
states_lr1.append(I0_lr1)

i = 0
while i < len(states_lr1):
    I = states_lr1[i]

    for X in symbols:
        goto_I_X = goto_lr1(I, X)

        if goto_I_X:
            if goto_I_X not in states_lr1:
                states_lr1.append(goto_I_X)

            transitions_lr1.append((i, X, states_lr1.index(goto_I_X)))

    i += 1

for idx, state in enumerate(states_lr1):
    print(f"\nEtat CLR I{idx} :")
    for item in state:
        print_item_lr1(item)

print("\n===== TRANSITIONS CLR =====")
for (src, symbol, dst) in transitions_lr1:
    print(f"I{src} -- {symbol} --> I{dst}")

print("\n===== TABLE CLR =====")

action_lr1 = {}
goto_table_lr1 = {}

for i in range(len(states_lr1)):
    action_lr1[i] = {}
    goto_table_lr1[i] = {}

    for t in term:
        action_lr1[i][t] = ""
    action_lr1[i]['$'] = ""

    for nt in nterm:
        goto_table_lr1[i][nt] = ""

for (src, symbol, dst) in transitions_lr1:
    if symbol in term:
        if action_lr1[src][symbol] != "" and action_lr1[src][symbol] != f"s{dst}":
            print(f"Conflit CLR dans ACTION[{src}][{symbol}] : {action_lr1[src][symbol]} / s{dst}")
        else:
            action_lr1[src][symbol] = f"s{dst}"
    elif symbol in nterm:
        goto_table_lr1[src][symbol] = dst

for i, state in enumerate(states_lr1):
    for (rule_index, dot, lookahead) in state:
        rule = rules_aug[rule_index]
        right = rule['right']
        left = rule['left']

        if dot == len(right):
            if left == axiom_aug and lookahead == '$':
                if action_lr1[i]['$'] != "" and action_lr1[i]['$'] != "acc":
                    print(f"Conflit CLR dans ACTION[{i}][$] : {action_lr1[i]['$']} / acc")
                else:
                    action_lr1[i]['$'] = "acc"
            else:
                if action_lr1[i][lookahead] != "" and action_lr1[i][lookahead] != f"r{rule_index}":
                    print(f"Conflit CLR dans ACTION[{i}][{lookahead}] : {action_lr1[i][lookahead]} / r{rule_index}")
                else:
                    action_lr1[i][lookahead] = f"r{rule_index}"

print("\n--- ACTION CLR ---")
for i in range(len(states_lr1)):
    print(f"I{i} : {action_lr1[i]}")

print("\n--- GOTO CLR ---")
for i in range(len(states_lr1)):
    print(f"I{i} : {goto_table_lr1[i]}")

# =========================================================
# PARTIE 9 : LALR
# =========================================================

def core_lr1(state):
    core = set()
    for (rule_index, dot, lookahead) in state:
        core.add((rule_index, dot))
    return frozenset(core)

print("\n===== NOYAUX DES ETATS CLR =====")
for i, state in enumerate(states_lr1):
    print(f"\nNoyau de I{i} :")
    for item in sorted(core_lr1(state)):
        print(item)

core_groups = {}

for i, state in enumerate(states_lr1):
    c = core_lr1(state)
    if c not in core_groups:
        core_groups[c] = []
    core_groups[c].append(i)

print("\n===== GROUPES DE NOYAUX (LALR) =====")
group_id = 0
for core, lst in core_groups.items():
    print(f"Groupe {group_id} : états {lst}")
    group_id += 1

lalr_states = []
core_to_lalr = {}
old_to_new = {}

for core, old_states in core_groups.items():
    merged = set()

    for s in old_states:
        for item in states_lr1[s]:
            merged.add(item)

    new_index = len(lalr_states)
    lalr_states.append(merged)
    core_to_lalr[core] = new_index

    for s in old_states:
        old_to_new[s] = new_index

print("\n===== ETATS LALR =====")
for i, state in enumerate(lalr_states):
    print(f"\nEtat LALR I{i} :")
    for item in state:
        print_item_lr1(item)

lalr_transitions = []

for (src, symbol, dst) in transitions_lr1:
    new_src = old_to_new[src]
    new_dst = old_to_new[dst]
    trans = (new_src, symbol, new_dst)

    if trans not in lalr_transitions:
        lalr_transitions.append(trans)

print("\n===== TRANSITIONS LALR =====")
for (src, symbol, dst) in lalr_transitions:
    print(f"I{src} -- {symbol} --> I{dst}")

print("\n===== TABLE LALR =====")

action_lalr = {}
goto_lalr = {}

for i in range(len(lalr_states)):
    action_lalr[i] = {}
    goto_lalr[i] = {}

    for t in term:
        action_lalr[i][t] = ""
    action_lalr[i]['$'] = ""

    for nt in nterm:
        goto_lalr[i][nt] = ""

for (src, symbol, dst) in lalr_transitions:
    if symbol in term:
        if action_lalr[src][symbol] != "" and action_lalr[src][symbol] != f"s{dst}":
            print(f"Conflit LALR dans ACTION[{src}][{symbol}] : {action_lalr[src][symbol]} / s{dst}")
        else:
            action_lalr[src][symbol] = f"s{dst}"
    elif symbol in nterm:
        goto_lalr[src][symbol] = dst

for i, state in enumerate(lalr_states):
    for (rule_index, dot, lookahead) in state:
        rule = rules_aug[rule_index]
        right = rule['right']
        left = rule['left']

        if dot == len(right):
            if left == axiom_aug and lookahead == '$':
                if action_lalr[i]['$'] != "" and action_lalr[i]['$'] != "acc":
                    print(f"Conflit LALR dans ACTION[{i}][$] : {action_lalr[i]['$']} / acc")
                else:
                    action_lalr[i]['$'] = "acc"
            else:
                if action_lalr[i][lookahead] != "" and action_lalr[i][lookahead] != f"r{rule_index}":
                    print(f"Conflit LALR dans ACTION[{i}][{lookahead}] : {action_lalr[i][lookahead]} / r{rule_index}")
                else:
                    action_lalr[i][lookahead] = f"r{rule_index}"

print("\n--- ACTION LALR ---")
for i in range(len(lalr_states)):
    print(f"I{i} : {action_lalr[i]}")

print("\n--- GOTO LALR ---")
for i in range(len(lalr_states)):
    print(f"I{i} : {goto_lalr[i]}")

# =========================================================
# PARTIE 10 : Parsing SLR
# =========================================================

print("\n===== PARSING SLR =====")

stack = [0]
i = 0

while True:
    state = stack[-1]
    symbol = word[i]
    act = action[state][symbol]

    print("Pile =", stack, "| Mot restant =", word[i:], "| Action =", act)

    if act == "":
        print("Erreur : mot rejeté ❌")
        break

    elif act == "acc":
        print("Mot reconnu en SLR ✅")
        break

    elif act[0] == 's':
        next_state = int(act[1:])
        stack.append(next_state)
        i += 1

    elif act[0] == 'r':
        rule_index = int(act[1:])
        rule = rules_aug[rule_index]
        left = rule['left']
        right = rule['right']

        print("Réduction par :", left, "->", " ".join(right) if right else "ε")

        for _ in right:
            stack.pop()

        state2 = stack[-1]
        next_state = goto_table[state2][left]
        stack.append(next_state)

# =========================================================
# PARTIE 11 : Parsing CLR
# =========================================================

print("\n===== PARSING CLR =====")

stack = [0]
i = 0

while True:
    state = stack[-1]
    symbol = word[i]
    act = action_lr1[state][symbol]

    print("Pile =", stack, "| Mot restant =", word[i:], "| Action =", act)

    if act == "":
        print("Erreur : mot rejeté ❌")
        break

    elif act == "acc":
        print("Mot reconnu en CLR ✅")
        break

    elif act[0] == 's':
        next_state = int(act[1:])
        stack.append(next_state)
        i += 1

    elif act[0] == 'r':
        rule_index = int(act[1:])
        rule = rules_aug[rule_index]
        left = rule['left']
        right = rule['right']

        print("Réduction par :", left, "->", " ".join(right) if right else "ε")

        for _ in right:
            stack.pop()

        state2 = stack[-1]
        next_state = goto_table_lr1[state2][left]
        stack.append(next_state)

# =========================
# GRAMMAIRE FRANCAISE
# =========================

axiom = 'PHRASE'
nterm = ['PHRASE','SUJET','VERBE','COMP','ARTICLE','NOM','NOMP']
empty = '\u03b5'

rules = [
    {'left':'PHRASE','right':['SUJET','VERBE','COMP']},

    {'left':'SUJET','right':['NOMP']},
    {'left':'SUJET','right':['ARTICLE','NOM']},

    {'left':'COMP','right':['ARTICLE','NOM']},

    {'left':'VERBE','right':['mange']},
    {'left':'VERBE','right':['aime']},

    {'left':'ARTICLE','right':['le']},
    {'left':'ARTICLE','right':['la']},

    {'left':'NOM','right':['chat']},
    {'left':'NOM','right':['table']},

    {'left':'NOMP','right':['Robert']}
]

word = ['Robert','mange','la','table']
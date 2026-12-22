# Borrowed from https://github.com/ErikHaag/PythonZoo/blob/main/main.py#L41C1-L124C18
agreements = ("y", "yes", "yep")

# amount of additions, changes, or deletions required to convert s into t
def levenshtein_distance(s:str, t:str) -> int:
    row_0 = [i for i in range(len(t) + 1)]
    row_1 = [0 for _ in range(len(t) + 1)]
    for i in range(len(s)):
        row_1[0] = i + 1
        for j in range(len(t)):
            deletion_cost = row_0[j + 1] + 1
            insertion_cost = row_1[j] + 1
            substitution_cost = row_0[j]
            if s[i] != t[j]:
                substitution_cost += 1
            row_1[j + 1] = min([deletion_cost, insertion_cost, substitution_cost])
        
        # swap the lists
        [row_0, row_1] = [row_1, row_0]
    return row_0.pop()

def display_columns(l : list[str], columns : int = 2) -> None:
    column = 0
    for line in l:
        if columns <= 1:
            print(line)
        elif column == 0:
            print(line, end="")
        elif column == columns -1:
            print("   ", line)
        else:
            print("   ", line, end="")
        column = (column + 1) % columns
    if column != 0:
        print()

def prompt(prompt : str) -> str:
    print(prompt)
    answer = input("> ").strip()
    if answer == "":
        answer = "back"
    return answer

def prompt_options(prompt : str, options : list[str] = [], additions : list[str] = [], columns : int = 2, include_back : bool = True) -> str:
    global agreements
    
    has_additions = len(additions) != 0
    if has_additions:
        if len(options) != len(additions):
            raise ValueError("additions must be empty or have the same length as options")
    if include_back:
        options.append("back")
        if has_additions:
            additions.append("")
    while True:
        print(prompt)
        display = options
        if has_additions:
            display = [o + " " + a for o, a in zip(options, additions)]
        display_columns(display, columns)
        print()
        # get desired request
        answer = input("> ").strip()
        if answer in options:
            break
        # if request isn't valid, find the closest one
        closest_option = ""
        closest_distance = -1
        for option in options:
            dist = levenshtein_distance(answer, option)
            if dist < closest_distance or closest_distance == -1:
                closest_distance = dist
                closest_option = option
        # ensure the user agrees 
        agreement = input("\"" + answer + "\" is not a valid option, did you mean \"" + closest_option + "\"? ")
        if agreement.lower() in agreements:
            # if they agree, select it.
            answer = closest_option
            break    
    return answer
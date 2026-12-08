def linear_search(a, target):
    steps = []
    for i in range(len(a)):
        steps.append(("check", i, None))
        if a[i] == target:
            steps.append(("found", i, None))
            break
    return steps

def binary_search(a, target):
    steps = []
    low = 0
    high = len(a) - 1
    while low <= high:
        mid = (low + high) // 2
        steps.append(("check", mid, (low, high)))
        if a[mid] == target:
            steps.append(("found", mid, None))
            break
        elif a[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return steps


def interpolation_search(a, target):
    steps = []
    low = 0
    high = len(a) - 1
    while low <= high and a[low] <= target <= a[high]:
        if a[low] == a[high]:
            steps.append(("check", low, (low, high)))
            if a[low] == target:
                steps.append(("found", low, None))
            break
        pos = low + ((target - a[low]) * (high - low)) // (a[high] - a[low])
        steps.append(("check", pos, (low, high)))
        if a[pos] == target:
            steps.append(("found", pos, None))
            break
        elif a[pos] < target:
            low = pos + 1
        else:
            high = pos - 1
    return steps


SEARCH_NAMES = ["Linear search", "Binary search", "Interpolation search"]


# run the search with this name and return its steps
def run_search(name, a, target):
    if name == "Linear search":
        return linear_search(a, target)
    elif name == "Binary search":
        return binary_search(a, target)
    elif name == "Interpolation search":
        return interpolation_search(a, target)

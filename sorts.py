def bubble_sort(a):
    steps = []
    n = len(a)
    swapped = True
    while swapped:
        swapped = False
        for i in range(1, n):
            steps.append(("compare", i - 1, i))
            if a[i - 1] > a[i]:
                a[i - 1], a[i] = a[i], a[i - 1]
                steps.append(("swap", i - 1, i))
                swapped = True
        # unsorted part is shortened by one
        n -= 1
    return steps


def insertion_sort(a):
    steps = []
    n = len(a)
    for i in range(1, n):
        # x is the value to insert
        x = a[i]
        j = i - 1
        while j >= 0 and x < a[j]:
            steps.append(("compare", j, j + 1))
            a[j + 1] = a[j]
            steps.append(("write", j + 1, a[j]))
            j -= 1
        # the comparison that ended the loop
        if j >= 0:
            steps.append(("compare", j, j + 1))
        # do the insertion
        a[j + 1] = x
        steps.append(("write", j + 1, x))
    return steps


def selection_sort(a):
    steps = []
    n = len(a)
    for i in range(n - 1):
        smallest = i
        for j in range(i + 1, n):
            steps.append(("compare", smallest, j))
            if a[j] < a[smallest]:
                smallest = j
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            steps.append(("swap", i, smallest))
    return steps


def merge_sort(a):
    steps = []
    merge_sort_range(a, 0, len(a), steps)
    return steps


# sort a[low:high] by sorting each half and then merging them back together
def merge_sort_range(a, low, high, steps):
    if high - low <= 1:
        return
    mid = (low + high) // 2
    merge_sort_range(a, low, mid, steps)
    merge_sort_range(a, mid, high, steps)

    left = a[low:mid]
    right = a[mid:high]
    i = 0
    j = 0
    k = low
    while i < len(left) and j < len(right):
        steps.append(("compare", low + i, mid + j))
        if left[i] <= right[j]:
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        steps.append(("write", k, a[k]))
        k += 1
    # copy whatever is left over in either half
    while i < len(left):
        a[k] = left[i]
        steps.append(("write", k, a[k]))
        i += 1
        k += 1
    while j < len(right):
        a[k] = right[j]
        steps.append(("write", k, a[k]))
        j += 1
        k += 1


def quick_sort(a):
    steps = []
    quick_sort_range(a, 0, len(a) - 1, steps)
    return steps


# put the pivot (last item) in its final spot and then sort each side of it
def quick_sort_range(a, low, high, steps):
    if low >= high:
        return
    pivot = a[high]
    # everything before i is smaller than the pivot
    i = low
    for j in range(low, high):
        steps.append(("compare", j, high))
        if a[j] < pivot:
            if i != j:
                a[i], a[j] = a[j], a[i]
                steps.append(("swap", i, j))
            i += 1
    if i != high:
        a[i], a[high] = a[high], a[i]
        steps.append(("swap", i, high))
    quick_sort_range(a, low, i - 1, steps)
    quick_sort_range(a, i + 1, high, steps)


SORT_NAMES = ["Bubble", "Insertion", "Selection", "Merge", "Quick"]


# run the sort with this name on a and return its steps
def run_sort(name, a):
    if name == "Bubble":
        return bubble_sort(a)
    elif name == "Insertion":
        return insertion_sort(a)
    elif name == "Selection":
        return selection_sort(a)
    elif name == "Merge":
        return merge_sort(a)
    elif name == "Quick":
        return quick_sort(a)

import sys
from functools import lru_cache

# 1. Increase the recursion limit to handle N = 1000
sys.setrecursionlimit(2000)

# 2. Read input exactly as you requested
N = int(input())
r = int(input())
end = int(input())

@lru_cache(None)
def count_ways(n, is_current_one):
    """
    n: The number of soldiers left to place (counting backwards from N to 1).
    is_current_one: Boolean, is the soldier at the current position the number '1'?
    """
    # Base Case: The very first soldier (at position 1) MUST be 1.
    if n == 1:
        return 1 if is_current_one else 0

    if is_current_one:
        # If the current soldier is 1, the previous soldier 
        # must have been one of the (R-1) other types.
        # Since all "Not-1" types are symmetric, we multiply by (R-1).
        print("recurion count("+str(n-1)+")")
        return (r - 1) * count_ways(n - 1, False)
    else:
        # If the current soldier is a specific number k (where k != 1):
        # 1. The previous was 1 (1 way)
        # 2. The previous was any other type EXCEPT 1 or k (R-2 ways)
        print("elsepart   recurion count("+str(n-1)+")")
        return count_ways(n - 1, True) + (r - 2) * count_ways(n - 1, False)

# The goal is to find the ways for N soldiers where the LAST one is 'end'
# We check if 'end' is 1 to determine our starting state for the recursion.
print(count_ways(N, end == 1))
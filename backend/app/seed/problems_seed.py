"""Pre-seeded classic DSA problem set with sample/hidden tests and 4-language starter templates."""

from typing import Any, Dict, List

SEED_PROBLEMS: List[Dict[str, Any]] = [
    {
        "order": 1,
        "slug": "two-sum",
        "title": "Two Sum",
        "difficulty": "Easy",
        "tags": ["Array", "Hash Table"],
        "description": (
            "Given an array of integers `nums` of length `n` and an integer `target`, "
            "return the 0-based indices `i` and `j` (`i < j`) of the two numbers such that "
            "`nums[i] + nums[j] == target`.\n\n"
            "You may assume that each input has **exactly one** valid solution, and you may "
            "not use the same element twice."
        ),
        "input_format": (
            "Line 1: Integer `n` (number of elements)\n"
            "Line 2: `n` space-separated integers `nums[0] nums[1] ... nums[n-1]`\n"
            "Line 3: Integer `target`"
        ),
        "output_format": "Two space-separated 0-based indices `i j` with `i < j`.",
        "constraints": [
            "2 <= n <= 10^5",
            "-10^9 <= nums[i] <= 10^9",
            "-10^9 <= target <= 10^9",
            "Only one valid answer exists."
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {"input": "4\n2 7 11 15\n9", "output": "0 1", "explanation": "nums[0] + nums[1] = 2 + 7 = 9"},
            {"input": "3\n3 2 4\n6", "output": "1 2", "explanation": "nums[1] + nums[2] = 2 + 4 = 6"},
        ],
        "hidden_test_cases": [
            {"input": "2\n3 3\n6", "output": "0 1"},
            {"input": "5\n-3 4 3 90 1\n0", "output": "0 2"},
            {"input": "4\n-10 -25 -30 -41\n-55", "output": "1 2"},
            {"input": "5\n1000000000 -500000000 250000000 999999999 -1000000000\n0", "output": "0 4"},
            {"input": "6\n1 5 9 13 17 21\n38", "output": "4 5"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n\n"
                "int main(void) {\n"
                "    int n;\n"
                "    if (scanf(\"%d\", &n) != 1) return 0;\n"
                "    long long *nums = (long long *)malloc((size_t)n * sizeof(long long));\n"
                "    for (int i = 0; i < n; i++) {\n"
                "        scanf(\"%lld\", &nums[i]);\n"
                "    }\n"
                "    long long target;\n"
                "    scanf(\"%lld\", &target);\n\n"
                "    // Write your solution here: find indices i < j where nums[i] + nums[j] == target\n"
                "    // Print as: printf(\"%d %d\\n\", i, j);\n\n"
                "    free(nums);\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <iostream>\n"
                "#include <unordered_map>\n"
                "#include <vector>\n"
                "using namespace std;\n\n"
                "pair<int, int> solve(const vector<long long>& nums, long long target) {\n"
                "    // Write your solution here\n"
                "    return {-1, -1};\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    int n;\n"
                "    if (!(cin >> n)) return 0;\n"
                "    vector<long long> nums(n);\n"
                "    for (int i = 0; i < n; ++i) cin >> nums[i];\n"
                "    long long target;\n"
                "    cin >> target;\n\n"
                "    auto ans = solve(nums, target);\n"
                "    cout << ans.first << ' ' << ans.second << '\\n';\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "import sys\n\n"
                "def solve(nums: list[int], target: int) -> tuple[int, int]:\n"
                "    # Write your solution here\n"
                "    return (-1, -1)\n\n"
                "def main() -> None:\n"
                "    data = sys.stdin.read().split()\n"
                "    if not data:\n"
                "        return\n"
                "    n = int(data[0])\n"
                "    nums = [int(x) for x in data[1 : 1 + n]]\n"
                "    target = int(data[1 + n])\n"
                "    i, j = solve(nums, target)\n"
                "    print(i, j)\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static int[] solve(long[] nums, long target) {\n"
                "        // Write your solution here\n"
                "        return new int[]{-1, -1};\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        FastScanner fs = new FastScanner(System.in);\n"
                "        String first = fs.next();\n"
                "        if (first == null) return;\n"
                "        int n = Integer.parseInt(first);\n"
                "        long[] nums = new long[n];\n"
                "        for (int i = 0; i < n; i++) nums[i] = Long.parseLong(fs.next());\n"
                "        long target = Long.parseLong(fs.next());\n"
                "        int[] ans = solve(nums, target);\n"
                "        System.out.println(ans[0] + \" \" + ans[1]);\n"
                "    }\n\n"
                "    static class FastScanner {\n"
                "        BufferedReader br;\n"
                "        StringTokenizer st;\n"
                "        FastScanner(InputStream in) { br = new BufferedReader(new InputStreamReader(in)); }\n"
                "        String next() throws IOException {\n"
                "            while (st == null || !st.hasMoreTokens()) {\n"
                "                String line = br.readLine();\n"
                "                if (line == null) return null;\n"
                "                st = new StringTokenizer(line);\n"
                "            }\n"
                "            return st.nextToken();\n"
                "        }\n"
                "    }\n"
                "}\n"
            ),
        },
    },
    {
        "order": 2,
        "slug": "valid-parentheses",
        "title": "Valid Parentheses",
        "difficulty": "Easy",
        "tags": ["String", "Stack"],
        "description": (
            "Given a string `s` containing only the characters `(`, `)`, `{`, `}`, `[`, and `]`, "
            "determine whether the bracket sequence is valid.\n\n"
            "A bracket string is valid if:\n"
            "1. Open brackets must be closed by the same type of brackets.\n"
            "2. Open brackets must be closed in the correct order.\n"
            "3. Every close bracket has a corresponding open bracket of the same type."
        ),
        "input_format": "Line 1: Non-empty string `s` composed of `()[]{}`.",
        "output_format": "Print `true` if `s` is valid, otherwise `false`.",
        "constraints": [
            "1 <= |s| <= 10^5",
            "s[i] is one of '(', ')', '{', '}', '[', ']'"
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {"input": "()[]{}", "output": "true", "explanation": "Each opening bracket is matched in order."},
            {"input": "(]", "output": "false", "explanation": "'(' cannot be closed by ']'."},
        ],
        "hidden_test_cases": [
            {"input": "{[()()]}", "output": "true"},
            {"input": "([)]", "output": "false"},
            {"input": "[", "output": "false"},
            {"input": "(()))", "output": "false"},
            {"input": "((({{{[[[]]]}}})))()[]{}", "output": "true"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n"
                "#include <string.h>\n"
                "#include <stdbool.h>\n\n"
                "bool isValid(const char *s) {\n"
                "    // Write your solution here\n"
                "    return false;\n"
                "}\n\n"
                "int main(void) {\n"
                "    static char s[100005];\n"
                "    if (scanf(\"%100000s\", s) != 1) return 0;\n"
                "    printf(\"%s\\n\", isValid(s) ? \"true\" : \"false\");\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <iostream>\n"
                "#include <stack>\n"
                "#include <string>\n"
                "using namespace std;\n\n"
                "bool isValid(const string& s) {\n"
                "    // Write your solution here\n"
                "    return false;\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    string s;\n"
                "    if (!(cin >> s)) return 0;\n"
                "    cout << (isValid(s) ? \"true\" : \"false\") << '\\n';\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "import sys\n\n"
                "def is_valid(s: str) -> bool:\n"
                "    # Write your solution here\n"
                "    return False\n\n"
                "def main() -> None:\n"
                "    s = sys.stdin.read().strip()\n"
                "    if not s:\n"
                "        return\n"
                "    print(\"true\" if is_valid(s) else \"false\")\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static boolean isValid(String s) {\n"
                "        // Write your solution here\n"
                "        return false;\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n"
                "        String s = br.readLine();\n"
                "        if (s == null) return;\n"
                "        System.out.println(isValid(s.trim()) ? \"true\" : \"false\");\n"
                "    }\n"
                "}\n"
            ),
        },
    },
    {
        "order": 3,
        "slug": "longest-substring-without-repeating-characters",
        "title": "Longest Substring Without Repeating Characters",
        "difficulty": "Medium",
        "tags": ["String", "Sliding Window", "Hash Table"],
        "description": (
            "Given a string `s` of visible non-whitespace ASCII characters, find the length "
            "of the **longest contiguous substring** that contains no repeating characters."
        ),
        "input_format": "Line 1: String `s`.",
        "output_format": "A single integer representing the maximum substring length.",
        "constraints": [
            "1 <= |s| <= 10^5",
            "s consists of printable non-whitespace ASCII characters."
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {"input": "abcabcbb", "output": "3", "explanation": "The longest substring without repeats is \"abc\", length 3."},
            {"input": "bbbbb", "output": "1", "explanation": "The longest substring is \"b\", length 1."},
        ],
        "hidden_test_cases": [
            {"input": "pwwkew", "output": "3"},
            {"input": "dvdf", "output": "3"},
            {"input": "a", "output": "1"},
            {"input": "abcdef0123456789!@#", "output": "19"},
            {"input": "abba", "output": "2"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <string.h>\n\n"
                "int lengthOfLongestSubstring(const char *s) {\n"
                "    // Write your sliding window solution here\n"
                "    return 0;\n"
                "}\n\n"
                "int main(void) {\n"
                "    static char s[100005];\n"
                "    if (scanf(\"%100000s\", s) != 1) return 0;\n"
                "    printf(\"%d\\n\", lengthOfLongestSubstring(s));\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <algorithm>\n"
                "#include <iostream>\n"
                "#include <string>\n"
                "#include <vector>\n"
                "using namespace std;\n\n"
                "int lengthOfLongestSubstring(const string& s) {\n"
                "    // Write your sliding window solution here\n"
                "    return 0;\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    string s;\n"
                "    if (!(cin >> s)) return 0;\n"
                "    cout << lengthOfLongestSubstring(s) << '\\n';\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "import sys\n\n"
                "def length_of_longest_substring(s: str) -> int:\n"
                "    # Write your sliding window solution here\n"
                "    return 0\n\n"
                "def main() -> None:\n"
                "    s = sys.stdin.read().strip()\n"
                "    if not s:\n"
                "        return\n"
                "    print(length_of_longest_substring(s))\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static int lengthOfLongestSubstring(String s) {\n"
                "        // Write your sliding window solution here\n"
                "        return 0;\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n"
                "        String s = br.readLine();\n"
                "        if (s == null) return;\n"
                "        System.out.println(lengthOfLongestSubstring(s.trim()));\n"
                "    }\n"
                "}\n"
            ),
        },
    },
    {
        "order": 4,
        "slug": "merge-intervals",
        "title": "Merge Intervals",
        "difficulty": "Medium",
        "tags": ["Array", "Sorting", "Intervals"],
        "description": (
            "Given `n` closed intervals `[start_i, end_i]`, merge all overlapping intervals "
            "and output the resulting mutually disjoint intervals sorted in ascending order of `start`.\n\n"
            "Two intervals `[a, b]` and `[c, d]` overlap if `max(a, c) <= min(b, d)` (touching endpoints such as `[1, 4]` and `[4, 5]` also merge into `[1, 5]`)."
        ),
        "input_format": (
            "Line 1: Integer `n` (number of intervals)\n"
            "Next `n` lines: Two space-separated integers `start_i end_i`"
        ),
        "output_format": "Each merged interval on its own line as `start end`, sorted by `start`.",
        "constraints": [
            "1 <= n <= 10^4",
            "0 <= start_i <= end_i <= 10^9"
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {
                "input": "4\n1 3\n2 6\n8 10\n15 18",
                "output": "1 6\n8 10\n15 18",
                "explanation": "Intervals [1,3] and [2,6] overlap and merge into [1,6].",
            },
            {
                "input": "2\n1 4\n4 5",
                "output": "1 5",
                "explanation": "Touching endpoints 4 and 4 merge into [1,5].",
            },
        ],
        "hidden_test_cases": [
            {"input": "4\n5 7\n1 3\n2 4\n8 10", "output": "1 4\n5 7\n8 10"},
            {"input": "3\n1 10\n2 6\n3 5", "output": "1 10"},
            {"input": "1\n7 7", "output": "7 7"},
            {"input": "5\n1 2\n1 2\n2 3\n4 5\n5 6", "output": "1 3\n4 6"},
            {"input": "4\n10 12\n7 8\n3 5\n0 1", "output": "0 1\n3 5\n7 8\n10 12"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n\n"
                "typedef struct {\n"
                "    long long start;\n"
                "    long long end;\n"
                "} Interval;\n\n"
                "int main(void) {\n"
                "    int n;\n"
                "    if (scanf(\"%d\", &n) != 1) return 0;\n"
                "    Interval *arr = (Interval *)malloc((size_t)n * sizeof(Interval));\n"
                "    for (int i = 0; i < n; i++) {\n"
                "        scanf(\"%lld %lld\", &arr[i].start, &arr[i].end);\n"
                "    }\n\n"
                "    // Write your solution here: sort intervals and print merged 'start end' lines\n\n"
                "    free(arr);\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <algorithm>\n"
                "#include <iostream>\n"
                "#include <vector>\n"
                "using namespace std;\n\n"
                "vector<pair<long long, long long>> mergeIntervals(vector<pair<long long, long long>>& intervals) {\n"
                "    // Write your solution here\n"
                "    return {};\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    int n;\n"
                "    if (!(cin >> n)) return 0;\n"
                "    vector<pair<long long, long long>> intervals(n);\n"
                "    for (int i = 0; i < n; ++i) {\n"
                "        cin >> intervals[i].first >> intervals[i].second;\n"
                "    }\n"
                "    auto merged = mergeIntervals(intervals);\n"
                "    for (const auto& p : merged) {\n"
                "        cout << p.first << ' ' << p.second << '\\n';\n"
                "    }\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "import sys\n\n"
                "def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:\n"
                "    # Write your solution here\n"
                "    return []\n\n"
                "def main() -> None:\n"
                "    data = sys.stdin.read().split()\n"
                "    if not data:\n"
                "        return\n"
                "    n = int(data[0])\n"
                "    intervals = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(n)]\n"
                "    for s, e in merge_intervals(intervals):\n"
                "        print(s, e)\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static List<long[]> mergeIntervals(long[][] intervals) {\n"
                "        // Write your solution here\n"
                "        return new ArrayList<>();\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        FastScanner fs = new FastScanner(System.in);\n"
                "        String first = fs.next();\n"
                "        if (first == null) return;\n"
                "        int n = Integer.parseInt(first);\n"
                "        long[][] intervals = new long[n][2];\n"
                "        for (int i = 0; i < n; i++) {\n"
                "            intervals[i][0] = Long.parseLong(fs.next());\n"
                "            intervals[i][1] = Long.parseLong(fs.next());\n"
                "        }\n"
                "        StringBuilder sb = new StringBuilder();\n"
                "        for (long[] iv : mergeIntervals(intervals)) {\n"
                "            sb.append(iv[0]).append(' ').append(iv[1]).append('\\n');\n"
                "        }\n"
                "        System.out.print(sb.toString());\n"
                "    }\n\n"
                "    static class FastScanner {\n"
                "        BufferedReader br;\n"
                "        StringTokenizer st;\n"
                "        FastScanner(InputStream in) { br = new BufferedReader(new InputStreamReader(in)); }\n"
                "        String next() throws IOException {\n"
                "            while (st == null || !st.hasMoreTokens()) {\n"
                "                String line = br.readLine();\n"
                "                if (line == null) return null;\n"
                "                st = new StringTokenizer(line);\n"
                "            }\n"
                "            return st.nextToken();\n"
                "        }\n"
                "    }\n"
                "}\n"
            ),
        },
    },
    {
        "order": 5,
        "slug": "coin-change",
        "title": "Coin Change",
        "difficulty": "Medium",
        "tags": ["Dynamic Programming", "BFS"],
        "description": (
            "You are given `n` integer coin denominations `coins` and an integer `amount` representing "
            "a total amount of money.\n\n"
            "Compute the **fewest number of coins** that you need to make up that amount. "
            "If that amount of money cannot be made up by any combination of the coins, print `-1`.\n\n"
            "You may assume that you have an infinite number of each kind of coin."
        ),
        "input_format": (
            "Line 1: Two space-separated integers `n` and `amount`\n"
            "Line 2: `n` space-separated integers `coins[0] ... coins[n-1]`"
        ),
        "output_format": "A single integer: the minimum number of coins, or `-1` if impossible.",
        "constraints": [
            "1 <= n <= 12",
            "1 <= coins[i] <= 10^4",
            "0 <= amount <= 10^4"
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {"input": "3 11\n1 2 5", "output": "3", "explanation": "11 = 5 + 5 + 1 uses 3 coins."},
            {"input": "1 3\n2", "output": "-1", "explanation": "Amount 3 cannot be formed using only 2-value coins."},
        ],
        "hidden_test_cases": [
            {"input": "2 0\n1 2", "output": "0"},
            {"input": "3 6\n1 3 4", "output": "2"},
            {"input": "3 30\n1 15 25", "output": "2"},
            {"input": "3 17\n2 4 6", "output": "-1"},
            {"input": "4 27\n1 2 5 10", "output": "4"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n\n"
                "int coinChange(const int *coins, int n, int amount) {\n"
                "    // Write your DP solution here\n"
                "    return -1;\n"
                "}\n\n"
                "int main(void) {\n"
                "    int n, amount;\n"
                "    if (scanf(\"%d %d\", &n, &amount) != 2) return 0;\n"
                "    int *coins = (int *)malloc((size_t)n * sizeof(int));\n"
                "    for (int i = 0; i < n; i++) scanf(\"%d\", &coins[i]);\n"
                "    printf(\"%d\\n\", coinChange(coins, n, amount));\n"
                "    free(coins);\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <algorithm>\n"
                "#include <iostream>\n"
                "#include <vector>\n"
                "using namespace std;\n\n"
                "int coinChange(const vector<int>& coins, int amount) {\n"
                "    // Write your DP solution here\n"
                "    return -1;\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    int n, amount;\n"
                "    if (!(cin >> n >> amount)) return 0;\n"
                "    vector<int> coins(n);\n"
                "    for (int i = 0; i < n; ++i) cin >> coins[i];\n"
                "    cout << coinChange(coins, amount) << '\\n';\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "import sys\n\n"
                "def coin_change(coins: list[int], amount: int) -> int:\n"
                "    # Write your DP solution here\n"
                "    return -1\n\n"
                "def main() -> None:\n"
                "    data = sys.stdin.read().split()\n"
                "    if not data:\n"
                "        return\n"
                "    n = int(data[0])\n"
                "    amount = int(data[1])\n"
                "    coins = [int(x) for x in data[2 : 2 + n]]\n"
                "    print(coin_change(coins, amount))\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static int coinChange(int[] coins, int amount) {\n"
                "        // Write your DP solution here\n"
                "        return -1;\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        FastScanner fs = new FastScanner(System.in);\n"
                "        String first = fs.next();\n"
                "        if (first == null) return;\n"
                "        int n = Integer.parseInt(first);\n"
                "        int amount = Integer.parseInt(fs.next());\n"
                "        int[] coins = new int[n];\n"
                "        for (int i = 0; i < n; i++) coins[i] = Integer.parseInt(fs.next());\n"
                "        System.out.println(coinChange(coins, amount));\n"
                "    }\n\n"
                "    static class FastScanner {\n"
                "        BufferedReader br;\n"
                "        StringTokenizer st;\n"
                "        FastScanner(InputStream in) { br = new BufferedReader(new InputStreamReader(in)); }\n"
                "        String next() throws IOException {\n"
                "            while (st == null || !st.hasMoreTokens()) {\n"
                "                String line = br.readLine();\n"
                "                if (line == null) return null;\n"
                "                st = new StringTokenizer(line);\n"
                "            }\n"
                "            return st.nextToken();\n"
                "        }\n"
                "    }\n"
                "}\n"
            ),
        },
    },
    {
        "order": 6,
        "slug": "word-ladder",
        "title": "Word Ladder",
        "difficulty": "Hard",
        "tags": ["BFS", "Hash Table", "Graph"],
        "description": (
            "A **transformation sequence** from word `beginWord` to word `endWord` using a dictionary "
            "`wordList` is a sequence of words `beginWord -> s_1 -> s_2 -> ... -> s_k` such that:\n"
            "- Every adjacent pair of words differs by **exactly one letter**.\n"
            "- Every `s_i` (`1 <= i <= k`) is in `wordList`. Note that `beginWord` does not need to be in `wordList`.\n"
            "- `s_k == endWord`.\n\n"
            "Given `beginWord`, `endWord`, and `wordList`, print the number of words in the **shortest** "
            "transformation sequence from `beginWord` to `endWord`, or `0` if no such sequence exists."
        ),
        "input_format": (
            "Line 1: `beginWord`\n"
            "Line 2: `endWord`\n"
            "Line 3: Integer `n` (number of words in `wordList`)\n"
            "Line 4: `n` space-separated words"
        ),
        "output_format": "A single integer: length of shortest transformation sequence, or `0` if impossible.",
        "constraints": [
            "1 <= |beginWord| <= 10",
            "|endWord| == |beginWord|",
            "1 <= n <= 5000",
            "All words contain only lowercase English letters."
        ],
        "time_limit_ms": 2000,
        "memory_limit_mb": 256,
        "sample_test_cases": [
            {
                "input": "hit\ncog\n6\nhot dot dog lot log cog",
                "output": "5",
                "explanation": "Shortest sequence: hit -> hot -> dot -> dog -> cog (5 words).",
            },
            {
                "input": "hit\ncog\n5\nhot dot dog lot log",
                "output": "0",
                "explanation": "endWord 'cog' is not present in wordList.",
            },
        ],
        "hidden_test_cases": [
            {"input": "a\nc\n3\na b c", "output": "2"},
            {"input": "red\ntax\n8\nted tex red tax tad den rex pee", "output": "4"},
            {"input": "hot\ndog\n2\nhot dog", "output": "0"},
            {"input": "game\nmath\n7\ngate mate math lame came gath maze", "output": "4"},
            {"input": "cold\nwarm\n7\ncord card ward warm tall mall fall", "output": "5"},
        ],
        "starter_code": {
            "c": (
                "#include <stdio.h>\n"
                "#include <stdlib.h>\n"
                "#include <string.h>\n\n"
                "int ladderLength(const char *beginWord, const char *endWord, char words[][16], int n) {\n"
                "    // Write your BFS solution here\n"
                "    return 0;\n"
                "}\n\n"
                "int main(void) {\n"
                "    char beginWord[16], endWord[16];\n"
                "    int n;\n"
                "    if (scanf(\"%15s %15s %d\", beginWord, endWord, &n) != 3) return 0;\n"
                "    char (*words)[16] = malloc((size_t)n * sizeof(*words));\n"
                "    for (int i = 0; i < n; i++) scanf(\"%15s\", words[i]);\n"
                "    printf(\"%d\\n\", ladderLength(beginWord, endWord, words, n));\n"
                "    free(words);\n"
                "    return 0;\n"
                "}\n"
            ),
            "cpp": (
                "#include <iostream>\n"
                "#include <queue>\n"
                "#include <string>\n"
                "#include <unordered_set>\n"
                "#include <vector>\n"
                "using namespace std;\n\n"
                "int ladderLength(const string& beginWord, const string& endWord, const vector<string>& wordList) {\n"
                "    // Write your BFS solution here\n"
                "    return 0;\n"
                "}\n\n"
                "int main() {\n"
                "    ios::sync_with_stdio(false);\n"
                "    cin.tie(nullptr);\n\n"
                "    string beginWord, endWord;\n"
                "    int n;\n"
                "    if (!(cin >> beginWord >> endWord >> n)) return 0;\n"
                "    vector<string> wordList(n);\n"
                "    for (int i = 0; i < n; ++i) cin >> wordList[i];\n"
                "    cout << ladderLength(beginWord, endWord, wordList) << '\\n';\n"
                "    return 0;\n"
                "}\n"
            ),
            "python": (
                "from collections import deque\n"
                "import sys\n\n"
                "def ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int:\n"
                "    # Write your BFS solution here\n"
                "    return 0\n\n"
                "def main() -> None:\n"
                "    data = sys.stdin.read().split()\n"
                "    if not data:\n"
                "        return\n"
                "    begin_word = data[0]\n"
                "    end_word = data[1]\n"
                "    n = int(data[2])\n"
                "    word_list = data[3 : 3 + n]\n"
                "    print(ladder_length(begin_word, end_word, word_list))\n\n"
                "if __name__ == \"__main__\":\n"
                "    main()\n"
            ),
            "java": (
                "import java.io.*;\n"
                "import java.util.*;\n\n"
                "public class Main {\n"
                "    public static int ladderLength(String beginWord, String endWord, List<String> wordList) {\n"
                "        // Write your BFS solution here\n"
                "        return 0;\n"
                "    }\n\n"
                "    public static void main(String[] args) throws Exception {\n"
                "        FastScanner fs = new FastScanner(System.in);\n"
                "        String beginWord = fs.next();\n"
                "        if (beginWord == null) return;\n"
                "        String endWord = fs.next();\n"
                "        int n = Integer.parseInt(fs.next());\n"
                "        List<String> wordList = new ArrayList<>(n);\n"
                "        for (int i = 0; i < n; i++) wordList.add(fs.next());\n"
                "        System.out.println(ladderLength(beginWord, endWord, wordList));\n"
                "    }\n\n"
                "    static class FastScanner {\n"
                "        BufferedReader br;\n"
                "        StringTokenizer st;\n"
                "        FastScanner(InputStream in) { br = new BufferedReader(new InputStreamReader(in)); }\n"
                "        String next() throws IOException {\n"
                "            while (st == null || !st.hasMoreTokens()) {\n"
                "                String line = br.readLine();\n"
                "                if (line == null) return null;\n"
                "                st = new StringTokenizer(line);\n"
                "            }\n"
                "            return st.nextToken();\n"
                "        }\n"
                "    }\n"
                "}\n"
            ),
        },
    },
]

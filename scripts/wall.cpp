// Rebuild the wall of one Botzone Chinese-Standard-Mahjong match from the seed in its finished log.
// usage: wall SEED      SEED is an integer (judge before 2026-12-27) or v2:<64 hex digits> (after it)
// output: the prevailing-wind number, then 136 tiles
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;

vector<string> sorted_tiles() {
    vector<string> t;
    for (int i = 1; i <= 9; i++)
        for (int j = 0; j < 4; j++)
            for (string s : {"W", "B", "T"}) t.push_back(s + to_string(i));
    for (int i = 1; i <= 4; i++) t.insert(t.end(), 4, "F" + to_string(i));
    for (int i = 1; i <= 3; i++) t.insert(t.end(), 4, "J" + to_string(i));
    return t;
}

// The server's libstdc++ is older than GCC 11: uniform_int_distribution divides, and
// std::shuffle draws two positions from one number. Written out so any compiler gives the same wall.
uint64_t below(mt19937& rng, uint64_t n) {
    uint64_t scale = 0xffffffffull / n, limit = n * scale, x;
    do x = rng(); while (x >= limit);
    return x / scale;
}

int main(int argc, char** argv) {
    if (argc != 2) { cerr << "usage: wall SEED\n"; return 2; }
    string seed = argv[1];
    vector<string> t = sorted_tiles();
    int wind;
    if (seed.rfind("v2:", 0) == 0) {
        vector<uint32_t> words;
        for (int i = 0; i < 8; i++) words.push_back(stoul(seed.substr(3 + i * 8, 8), nullptr, 16));
        seed_seq seq(words.begin(), words.end());
        mt19937 rng(seq);
        wind = rng() % 4;
        swap(t[1], t[below(rng, 2)]);
        for (size_t i = 2; i < t.size(); i += 2) {
            uint64_t a = i + 1, b = i + 2, x = below(rng, a * b);
            swap(t[i], t[x / b]);
            swap(t[i + 1], t[x % b]);
        }
    } else {
        srand(stoul(seed));
        wind = rand() % 4;
        // what random_shuffle does in libstdc++
        for (size_t i = 1; i < t.size(); i++) {
            size_t j = rand() % (i + 1);
            if (i != j) swap(t[i], t[j]);
        }
    }
    cout << wind;
    for (auto& s : t) cout << ' ' << s;
    cout << '\n';
}

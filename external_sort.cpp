#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <algorithm>
#include <sstream>
#include <chrono>
#include <filesystem>
#include <queue>
#include <iomanip>
#include <cstring>

using namespace std;
namespace fs = std::filesystem;

struct LiteraryWork {
    string author;
    string title;
    string genre;
    int pages;
    string publication_date;
    string availability;
    string original_line;

    LiteraryWork(const string& line) : original_line(line) {
        parseFromLine(line);
    }

    void parseFromLine(const string& line) {
        stringstream ss(line);
        string token;

        getline(ss, author, ',');
        getline(ss, title, ',');
        getline(ss, genre, ',');
        getline(ss, token, ',');
        pages = stoi(token);
        getline(ss, publication_date, ',');
        getline(ss, availability, ',');
    }

    string toLine() const { return original_line; }
};

template<bool Reverse>
struct CompareByAuthor {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.author > b.author;
        else return a.author < b.author;
    }
};
template<bool Reverse>
struct CompareByTitle {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.title > b.title;
        else return a.title < b.title;
    }
};
template<bool Reverse>
struct CompareByGenre {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.genre > b.genre;
        else return a.genre < b.genre;
    }
};
template<bool Reverse>
struct CompareByPages {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.pages > b.pages;
        else return a.pages < b.pages;
    }
};
template<bool Reverse>
struct CompareByPubDate {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.publication_date > b.publication_date;
        else return a.publication_date < b.publication_date;
    }
};
template<bool Reverse>
struct CompareByAvailability {
    bool operator()(const LiteraryWork& a, const LiteraryWork& b) const {
        if (Reverse) return a.availability > b.availability;
        else return a.availability < b.availability;
    }
};

class ExternalSortCPP {
private:
    string input_file, output_file, temp_dir;
    size_t memory_limit;
    int sort_key;
    bool reverse;
    vector<string> temp_files;

    size_t getFileSize(const string& filename) { return fs::file_size(filename); }
    string getTempFilename() {
        static int counter = 0;
        return temp_dir + "/temp_" + to_string(++counter) + ".csv";
    }

    template<bool Rev>
    void sortChunkByKey(vector<LiteraryWork>& works, int key) {
        switch(key) {
            case 0: sort(works.begin(), works.end(), CompareByAuthor<Rev>()); break;
            case 1: sort(works.begin(), works.end(), CompareByTitle<Rev>()); break;
            case 2: sort(works.begin(), works.end(), CompareByGenre<Rev>()); break;
            case 3: sort(works.begin(), works.end(), CompareByPages<Rev>()); break;
            case 4: sort(works.begin(), works.end(), CompareByPubDate<Rev>()); break;
            case 5: sort(works.begin(), works.end(), CompareByAvailability<Rev>()); break;
            default: sort(works.begin(), works.end(), CompareByAuthor<Rev>());
        }
    }

    void writeChunk(const vector<LiteraryWork>& works, const string& filename, const string& header) {
        ofstream out(filename);
        out << header << "\n";
        for (const auto& w : works) out << w.toLine() << "\n";
        out.close();
    }

public:
    ExternalSortCPP(const string& input, const string& output, int key, bool rev)
        : input_file(input), output_file(output), sort_key(key), reverse(rev) {
        string temp_dir_name = "temp_sort_cpp_" + to_string(
            chrono::system_clock::now().time_since_epoch().count());
        temp_dir = temp_dir_name;
        fs::create_directory(temp_dir);
        size_t file_size = getFileSize(input_file);
        memory_limit = file_size / 10;
        cout << "\n============================================================" << endl;
        cout << "ВНЕШНЯЯ СОРТИРОВКА (C++) – КАТАЛОГ ЛИТЕРАТУРЫ" << endl;
        cout << "============================================================" << endl;
        cout << "Входной файл: " << input_file << endl;
        cout << "Выходной файл: " << output_file << endl;
        const char* key_names[] = {"author","title","genre","pages","publication_date","availability"};
        cout << "Ключ сортировки: " << key_names[key] << endl;
        cout << "Порядок: " << (reverse ? "убывание" : "возрастание") << endl;
        cout << "Размер файла: " << file_size / (1024*1024) << " МБ" << endl;
        cout << "Лимит памяти (10%): " << memory_limit / (1024*1024) << " МБ" << endl;
        cout << "============================================================\n" << endl;
    }
    ~ExternalSortCPP() { cleanup(); }
    void cleanup() {
        for (const auto& f : temp_files) if (fs::exists(f)) fs::remove(f);
        if (fs::exists(temp_dir)) fs::remove_all(temp_dir);
    }

    pair<size_t, double> splitPhase() {
        cout << "ФАЗА 1: РАЗБИЕНИЕ" << endl;
        cout << "----------------------------------------" << endl;
        auto start = chrono::high_resolution_clock::now();
        ifstream in(input_file);
        if (!in.is_open()) throw runtime_error("Не удалось открыть файл: " + input_file);
        string header; getline(in, header);
        vector<LiteraryWork> buffer;
        size_t current_memory = 0, chunk_count = 0, total_records = 0;
        string line;
        while (getline(in, line)) {
            current_memory += line.size();
            buffer.emplace_back(line);
            total_records++;
            if (current_memory >= memory_limit) {
                if (reverse)
                    sortChunkByKey<true>(buffer, sort_key);
                else
                    sortChunkByKey<false>(buffer, sort_key);
                string temp_file = getTempFilename();
                writeChunk(buffer, temp_file, header);
                temp_files.push_back(temp_file);
                buffer.clear(); current_memory = 0; chunk_count++;
                if (chunk_count % 10 == 0) cout << "  Создано чанков: " << chunk_count << endl;
            }
        }
        if (!buffer.empty()) {
            if (reverse)
                sortChunkByKey<true>(buffer, sort_key);
            else
                sortChunkByKey<false>(buffer, sort_key);
            string temp_file = getTempFilename();
            writeChunk(buffer, temp_file, header);
            temp_files.push_back(temp_file);
            chunk_count++;
        }
        in.close();
        auto end = chrono::high_resolution_clock::now();
        double elapsed = chrono::duration<double>(end - start).count();
        cout << "  Создано " << chunk_count << " чанков" << endl;
        cout << "  Всего записей: " << total_records << endl;
        cout << "  Время разбиения: " << fixed << setprecision(2) << elapsed << " сек\n" << endl;
        return {total_records, elapsed};
    }

    double mergePhase() {
        cout << "ФАЗА 2: СЛИЯНИЕ" << endl;
        cout << "----------------------------------------" << endl;
        auto start = chrono::high_resolution_clock::now();
        if (temp_files.empty()) throw runtime_error("Нет временных файлов");
        
        auto cmp = [this](const pair<string, int>& a, const pair<string, int>& b) {
            LiteraryWork ea(a.first), eb(b.first);
            bool less;
            switch(sort_key) {
                case 0: less = ea.author < eb.author; break;
                case 1: less = ea.title < eb.title; break;
                case 2: less = ea.genre < eb.genre; break;
                case 3: less = ea.pages < eb.pages; break;
                case 4: less = ea.publication_date < eb.publication_date; break;
                case 5: less = ea.availability < eb.availability; break;
                default: less = ea.author < eb.author;
            }
            if (reverse) return !less;
            else return less;
        };
        
        priority_queue<pair<string, int>, vector<pair<string, int>>, decltype(cmp)> pq(cmp);
        vector<ifstream> file_streams;
        string header;
        for (size_t i = 0; i < temp_files.size(); i++) {
            file_streams.emplace_back(temp_files[i]);
            if (i == 0) getline(file_streams.back(), header);
            else { string dummy; getline(file_streams.back(), dummy); }
            string line;
            if (getline(file_streams.back(), line)) pq.push({line, i});
        }
        ofstream out(output_file);
        out << header << "\n";
        size_t output_count = 0;
        while (!pq.empty()) {
            auto top = pq.top(); pq.pop();
            out << top.first << "\n";
            output_count++;
            if (output_count % 50000 == 0) cout << "  Записано записей: " << output_count << endl;
            string next_line;
            if (getline(file_streams[top.second], next_line)) pq.push({next_line, top.second});
        }
        out.close();
        for (auto& fs : file_streams) fs.close();
        auto end = chrono::high_resolution_clock::now();
        double elapsed = chrono::duration<double>(end - start).count();
        cout << "  Записано " << output_count << " записей" << endl;
        cout << "  Время слияния: " << fixed << setprecision(2) << elapsed << " сек\n" << endl;
        return elapsed;
    }

    void run() {
        auto total_start = chrono::high_resolution_clock::now();
        size_t total_records = 0;
        double split_time = 0, merge_time = 0;
        try {
            auto split_result = splitPhase();
            total_records = split_result.first;
            split_time = split_result.second;
            if (temp_files.empty()) throw runtime_error("Нет данных для сортировки");
            merge_time = mergePhase();
        } catch (const exception& e) { cerr << "Ошибка: " << e.what() << endl; throw; }
        auto total_end = chrono::high_resolution_clock::now();
        double total_time = chrono::duration<double>(total_end - total_start).count();
        cout << "\n============================================================" << endl;
        cout << "ИТОГОВАЯ СТАТИСТИКА" << endl;
        cout << "============================================================" << endl;
        cout << "Всего записей: " << total_records << endl;
        cout << "Количество чанков: " << temp_files.size() << endl;
        cout << "Время разбиения: " << fixed << setprecision(2) << split_time << " сек" << endl;
        cout << "Время слияния: " << fixed << setprecision(2) << merge_time << " сек" << endl;
        cout << "Общее время: " << fixed << setprecision(2) << total_time << " сек" << endl;
        cout << "============================================================\n" << endl;
    }
};

int main(int argc, char* argv[]) {
    string input_file = "data.csv", output_file = "sorted.txt";
    int sort_key = 0;
    bool reverse = false;
    
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--reverse") == 0 || strcmp(argv[i], "-r") == 0) {
            reverse = true;
        } else if (i == 1) {
            input_file = argv[i];
        } else if (i == 2) {
            output_file = argv[i];
        } else if (i == 3 && !reverse) {
            sort_key = atoi(argv[i]);
        } else if (i == 4 && reverse) {
            sort_key = atoi(argv[i]);
        }
    }
    
    vector<string> args;
    for (int i = 1; i < argc; i++) args.push_back(argv[i]);
    reverse = false;
    sort_key = 0;
    input_file = "data.csv";
    output_file = "sorted.txt";
    for (size_t i = 0; i < args.size(); i++) {
        if (args[i] == "--reverse" || args[i] == "-r") {
            reverse = true;
        } else if (i == 0 && args[i][0] != '-') {
            input_file = args[i];
        } else if (i == 1 && args[i][0] != '-') {
            output_file = args[i];
        } else if (i == 2 && args[i][0] != '-') {
            sort_key = stoi(args[i]);
        }
    }
    
    try {
        ExternalSortCPP sorter(input_file, output_file, sort_key, reverse);
        sorter.run();
    } catch (const exception& e) { cerr << "Ошибка: " << e.what() << endl; return 1; }
    return 0;
}
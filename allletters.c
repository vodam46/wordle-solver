#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <pthread.h>

#define LENGTH_OF_WORD 6

struct wordtype {
	uint32_t bits;
	char* string;
};

unsigned word_length = 0;
unsigned word_count = 0;
struct wordtype* words = NULL;

uint32_t convert_word(char* word) {
	uint32_t ret = 0;
	for (int i = 0; i < 5; i++) {
		char l = word[i];
		ret |= 1u<<(tolower(l)-'a');
	}
	return ret;
}

void add_word(char* word) {
	if (strlen(word) != 5) return;
	uint32_t bits = convert_word(word);
	if (__builtin_popcount(bits) != 5) return;
	for (int i = 0; i < word_count; i++)
		if (!strcmp(word, words[i].string))
			return;

	if (word_count >= word_length) {
		word_length += 1;
		word_length *= 2;
		words = realloc(words, word_length*sizeof(struct wordtype));
	}
	words[word_count].string = malloc(LENGTH_OF_WORD*sizeof(char));
	memcpy(words[word_count].string, word, LENGTH_OF_WORD*sizeof(char));
	words[word_count].bits = bits;
	word_count++;
}

void load_word_file(char* filename) {
	FILE* f = fopen(filename, "r");

	char buffer[LENGTH_OF_WORD];
	while (fgets(buffer, LENGTH_OF_WORD, f)) {
		buffer[5] = 0;
		add_word(buffer);
	}

	fclose(f);
}

#define BYTE_TO_BINARY_PATTERN "%c%c%c%c%c%c%c%c"
#define BYTE_TO_BINARY(byte)  \
  ((byte) & 0x80 ? '1' : '0'), \
  ((byte) & 0x40 ? '1' : '0'), \
  ((byte) & 0x20 ? '1' : '0'), \
  ((byte) & 0x10 ? '1' : '0'), \
  ((byte) & 0x08 ? '1' : '0'), \
  ((byte) & 0x04 ? '1' : '0'), \
  ((byte) & 0x02 ? '1' : '0'), \
  ((byte) & 0x01 ? '1' : '0')

void recursive(uint32_t curword, char* curwords[5], int depth, int index) {
	if (depth == 5) {
		for (int i = 0; i < depth-1; i++)
			printf("%s,", curwords[i]);
		printf("%s\n", curwords[depth-1]);
		return;
	}

	for (int i = index; i < word_count; i++) {
		if ((curword & words[i].bits) == 0) {
			curwords[depth] = words[i].string;
			recursive(curword|words[i].bits, curwords, depth+1, i+1);
		}
	}
}

#define TH_NUM 32

void* caller_func(void* arg) {
	long id = (long)arg;

	char* curwords[5];

	long step = word_length/TH_NUM;
	for (long i = id*step; i < (id+1)*step; i++) {
		curwords[0] = words[i].string;
		recursive(words[i].bits, curwords, 1, i+1);
	}

	return NULL;
}

int main() {
	// load_word_file("./english.txt");
	load_word_file("./valid-wordle-words.txt");
	fprintf(stderr, "%d\n", word_count);

	pthread_t threads[TH_NUM];
	for (long i = 0; i < TH_NUM; i++) {
		pthread_create(&threads[i], NULL, caller_func, (void*)i);
	}
	for (int i = 0; i < TH_NUM; i++) {
		pthread_join(threads[i], NULL);
	}

	for (int i = 0; i < word_length; i++)
		free(words[i].string);
	free(words);
}

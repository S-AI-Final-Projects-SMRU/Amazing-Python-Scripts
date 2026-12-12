import random
import string


def speak_like_yoda(sentence):
    """
    Translate the input sentence into Yoda-speak.

    :param sentence: input string
    :return: None; prints the shuffled translation

    Worst-case time and auxiliary space are O(n) for n input characters.
    The punctuation set is fixed, and the word count is bounded by n.
    """
    sentence = sentence.lower()
    for p in string.punctuation.replace("'", ''):
        sentence = sentence.replace(p, '')
    words = sentence.split()
    random.shuffle(words)
    new_sent = ' '.join(words)
    print('\nYour Yodenglish sentence: ')
    print(new_sent.capitalize())


if __name__ == '__main__':
    print('Your English sentence: ')
    sentence = str(input())
    speak_like_yoda(sentence)

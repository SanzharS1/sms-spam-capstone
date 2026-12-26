export type Lang = 'en' | 'ru' | 'kk'

export const strings = {
  en: {
    title: 'SMS Check', intro: 'Paste a message to see whether it looks like spam and why.',
    input: 'Message text', check: 'Check message', checking: 'Checking…',
    spam: 'Looks like spam', ham: 'Does not look like spam', probability: 'Spam probability',
    why: 'Words that influenced the result', toSpam: 'towards spam', toHam: 'towards not spam',
    note: 'This is an automatic result of an AI model. It can be wrong and is not a guarantee.',
    not_evaluated: 'No verdict', notEvaluated: 'The model has not been evaluated for this language or these words, so it gives no verdict. This does not mean the message is safe.',
    privacy: 'The message text is not stored.', history: 'This session', wrong: 'Report as wrong',
    reported: 'Reported', error: 'The message could not be checked. Try again.',
  },
  ru: {
    title: 'Проверка SMS', intro: 'Вставьте сообщение, чтобы узнать, похоже ли оно на спам и почему.',
    input: 'Текст сообщения', check: 'Проверить', checking: 'Проверяем…',
    spam: 'Похоже на спам', ham: 'Не похоже на спам', probability: 'Вероятность спама',
    why: 'Слова, повлиявшие на результат', toSpam: 'в пользу спама', toHam: 'против спама',
    note: 'Это автоматический результат модели ИИ. Он может быть ошибочным и не является гарантией.',
    not_evaluated: 'Без вердикта', notEvaluated: 'Для этого языка или этих слов модель не проверялась, поэтому вердикта нет. Это не значит, что сообщение безопасно.',
    privacy: 'Текст сообщения не сохраняется.', history: 'Эта сессия', wrong: 'Результат неверный',
    reported: 'Отмечено', error: 'Не удалось проверить сообщение. Попробуйте ещё раз.',
  },
  kk: {
    title: 'SMS тексеру', intro: 'Хабарламаны қойыңыз: оның спамға ұқсайтынын және себебін көрсетеміз.',
    input: 'Хабарлама мәтіні', check: 'Тексеру', checking: 'Тексерілуде…',
    spam: 'Спамға ұқсайды', ham: 'Спамға ұқсамайды', probability: 'Спам ықтималдығы',
    why: 'Нәтижеге әсер еткен сөздер', toSpam: 'спам пайдасына', toHam: 'спамға қарсы',
    note: 'Бұл – ЖИ моделінің автоматты нәтижесі. Ол қате болуы мүмкін және кепілдік емес.',
    not_evaluated: 'Үкім жоқ', notEvaluated: 'Модель бұл тіл немесе бұл сөздер үшін бағаланбаған, сондықтан үкім берілмейді. Бұл хабарлама қауіпсіз дегенді білдірмейді.',
    privacy: 'Хабарлама мәтіні сақталмайды.', history: 'Осы сессия', wrong: 'Нәтиже қате',
    reported: 'Белгіленді', error: 'Хабарламаны тексеру мүмкін болмады. Қайталап көріңіз.',
  },
} satisfies Record<Lang, Record<string, string>>

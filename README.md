### Code-only туршилт
Docstring-гүй кодыг AI-д өгөхөд 63 тест гарсан бөгөөд хуучин кодод бүгд давсан
(results/pytest-ai-code-only.txt: 63 passed). Засарсан кодод 8 нь унасан
(results/pytest-ai-code-only-on-fixed.txt: 8 failed, 55 passed). Унасан тестүүдийн нэр
("only_at_sign_currently_returns_true", "multiple_at_signs_currently_returns_true")
AI кодын одоогийн зан төлөвийг үнэн гэж үзэж, буруу үр дүнг баталгаажуулснаа харуулна.
Харин спецификацитай үед 40 тестээс 9 нь зөрүүг илрүүлсэн (results/pytest-ai-before.txt).
Дүгнэлт: AI юуг үнэн гэж үзэх нь оролтоос хамаарна. Кодыг л өгвөл кодыг, спецификацийг
өгвөл спецификацийг баримтална, иймээс prompt-д үнэний эх сурвалжийг ил зааж өгөх ёстой.

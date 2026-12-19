# Ажил 1 — Prompt

AI: Claude Sonnet 5.5 | Огноо: 2026-12-19

## Prompt
Playwright тестийн `page.locator('#loginBtn').click()` локатор demo-v2.html дээр
эвдэрсэн (TimeoutError). Доорх шинэ DOM дээр эвдэрсэн локаторын оронд шинэ локатор
санал болго, итгэлцлийн үндэслэлээ тайлбарла.

<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>


## AI-ийн хариулт (түүхий)
Санал болгож буй локатор
ts
await page.getByRole('button', { name: 'Нэвтрэх' }).click();
Яагаад эвдэрсэн бэ

#loginBtn гэсэн id нь v2 дизайнд устсан. Одоо товч зөвхөн class="btn btn-primary" болон type="submit" атрибуттай. TimeoutError нь элемент олдохгүй байгаагийн шууд шинж юм.

Итгэлцлийн үндэслэл

Өндөр итгэлтэй (~90%). Шалтгаанууд:

Өвөрмөц байдал: Өгөгдсөн DOM-д <button> ганцхан байна, тиймээс getByRole('button', { name: 'Нэвтрэх' }) нэг л элементтэй таарна. Playwright strict mode-д зөрчил гарахгүй.
Тогтвортой байдал: Role + нэр нь хэрэглэгчид харагдах бүтцэд суурилдаг тул CSS класс, id солигдоход (яг одоо тохиолдсон шиг) эвдрэх магадлал бага. btn-primary гэх мэт стилийн класс дээр тулгуурласан локатор дараагийн дахин дизайнд дахин эвдэрнэ.
Хандалтын чадвар: Энэ нь a11y-тэй нийцсэн хандлага бөгөөд Playwright-ийн албан ёсны зөвлөмжтэй нийцнэ.
Эрсдэлүүд
Хэл/текст өөрчлөгдвөл (жишээ нь "Нэвтрэх" → "Нэвтэрч орох", эсвэл олон хэлний дэмжлэг нэмбэл) локатор эвдэрнэ.
Хуудсан дээр өөр "Нэвтрэх" товч нэмэгдвэл (жишээ нь header дахь холбоос-товч) strict mode алдаа гарна. Тэр үед хүрээг нарийвчилна.
Нөөц сонголтууд

Илүү бат бөх болгохыг хүсвэл:

ts
// Формоор хязгаарлах (олон товч гарвал)
await page.locator('form.auth-form').getByRole('button', { name: 'Нэвтрэх' }).click();

// Текст хамааралгүй, бүтцэд суурилсан
await page.locator('form.auth-form button[type="submit"]').click();
Урт хугацааны зөвлөмж

Хамгийн тогтвортой шийдэл бол хөгжүүлэгчээс товч дээр data-testid="login-submit" нэмүүлж, дараа нь page.getByTestId('login-submit') ашиглах явдал юм. Ингэвэл дизайн болон орчуулга өөрчлөгдөхөд тест эвдрэхгүй.

Эх DOM-оос би зөвхөн энэ хэсгийг харж байгаа тул бодит хуудсанд динамикаар нэмэгдэх элемент (модал, cookie banner гэх мэт) байгаа эсэхийг шалгаж чадахгүй. npx playwright test --ui эсвэл codegen дээр локаторыг баталгаажуулахыг зөвлөе.


## Миний сонголт
AI-ийн үндсэн санал нь семантик локатортой давхцсан тул self-healing тестэд
AI-ийн нөөц санал №2-ыг (form.auth-form button[type="submit"]) ашигласан.

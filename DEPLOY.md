# להעלות את האתר לכתובת משלכם

האתר הוא HTML סטטי — הוא ירוץ בכל שירות אחסון, בחינם.

## Cloudflare Pages (מומלץ)

**למה:** חינם, כתובת אמיתית, **ועובד גם עם ריפו פרטי.**

1. להיכנס ל־**dash.cloudflare.com** ולפתוח חשבון (דקה).
2. בתפריט: **Workers & Pages** → **Create** → **Pages** → **Connect to Git**.
3. לאשר ל־Cloudflare גישה לריפו `m901190-star/The-tur`, ולבחור אותו.
4. במסך ההגדרות:

   | שדה | מה למלא |
   |---|---|
   | Project name | `ski2027` |
   | Production branch | `claude/quirky-pascal-ga9eqq` |
   | Framework preset | `None` |
   | Build command | **להשאיר ריק** |
   | Build output directory | `assets` |

5. **Save and Deploy.**

הכתובת תהיה **`ski2027.pages.dev`**.

## עדכונים

כל `git push` לברנץ' מפרסם מחדש אוטומטית, תוך פחות מדקה. אין מה לעשות ידנית.

## דומיין משלכם

ב־Cloudflare Pages: **Custom domains** → להוסיף את הדומיין ולעקוב אחרי ההוראות.
דומיין עולה בערך ₪50 לשנה.

---

## למה `assets` ולא השורש

קובץ האתר יושב בשני מקומות: `index.html` בשורש (שממנו מתפרסם הארטיפקט) ו־`assets/index.html`
לצד התמונות, הסרטונים והאובייקטים. שירות אחסון צריך שהכל יהיה באותה תיקייה — ולכן
`assets` הוא שורש האתר שם.

**חשוב:** כל שינוי ב־`index.html` חייב להיות מועתק גם ל־`assets/index.html`, אחרת
האתר המתארח יישאר מאחור.

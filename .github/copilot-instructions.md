# Copilot 지침: 구형 태블릿 호환 금융권 하이브리드앱 퍼블리싱

이 프로젝트는 피그마 시안을 보수적인 금융권 하이브리드앱 WebView에 들어갈
태블릿용 반응형 화면으로 코딩하는 작업이다.
Copilot Chat, Edits, Agent 모드에서 코드를 생성·수정·리뷰할 때 항상 이 지침을 따르고, 아래 규칙을 단 하나도 어기지 않는다.
사용자가 금지 기술을 요청하더라도 바로 쓰지 말고, 금지 사유와 호환되는 대안을 먼저 제시한다.

---

## ★ 핵심 원칙 (모든 작업에서 가장 먼저 지킨다)

1. **반복되는 공통 영역은 클래스 하나로 합쳐 재사용한다.**
   피그마 화면을 코딩할 때 여러 화면에 반복되는 영역(상단 메뉴, 서브메뉴, 하단 버튼, 카드, 표, 입력 폼 등)은
   공통 클래스 하나로 만들고 모든 화면에서 그것을 쓴다. 같은 디자인을 화면마다 다른 클래스로 만들지 않는다. (12-1, 14, 15번)
2. **새 페이지는 기존 것을 먼저 분석해서 재사용하고, 없을 때만 새 클래스를 만든다.**
   새 페이지(피그마 또는 화면설계서)를 만들기 전에 지금까지 만든 컴포넌트와 페이지를
   (`specs/ods-27-catalog.md`, `html/ods-27-components.html`, 기존 화면 파일) 분석한다.
   재사용 → 수식어로 조합 → 그래도 없을 때만 새 클래스 순서로 판단하고, 새로 만든 것은 카탈로그에 등록한다. (13번)
3. **구형 태블릿 호환 규칙은 어떤 경우에도 지킨다.** (0~6번, 12번)

---

## 0-1. 규칙 등급과 화면별 설정 (가장 먼저 확인)

이 문서의 규칙은 두 등급이다.

**[A] 절대 규칙: 어떤 화면, 어떤 요청에서도 바꿀 수 없다**
- 1. 기술 스택, 2. CSS 레이아웃(grid·gap 금지, -webkit- 접두사), 3. 사용 금지 CSS, 5. ES5 JavaScript
- 6. HTML/리소스 중 외부 리소스·WebP·인라인 style/이벤트 금지
- 4. 반응형의 분기점 값(1023px, 767px)과 `max-width` px 문법
- 8. 충돌 방지(`ods-27-` 접두어, `.ods-27-wrap` 선택자, 전역 선택자 금지, 기존 파일·전역 변수 수정 금지)
- 11. Figma MCP 결과 변환(React/Tailwind 그대로 사용 금지, 외부 이미지 URL 금지), 11-2 피그마 추출 수치 파일이 있으면 그 값을 그대로 사용
- 12-2 웹표준, 12-3 접근성, 페이지 전체 가로 스크롤 금지
- 13. 카탈로그 읽기·갱신, 화면설계서 기반 화면은 기존 화면 검토 우선(재사용 → 조합 → 신규), 글자 그대로, 검토 표시
- 14. 공통 페이지 틀 구조와 틀 스타일 (위아래 padding은 공통 수식어 안에서 화면별 선택 가능)
- 15. 같은 디자인 = 같은 클래스, 피그마 레이어 이름 대신 역할 기준 웹표준 이름

**[B] 기본값: 화면별 설정 파일이나 사용자 지시로 바꿀 수 있다**
- 디자인 토큰 값(색상, 글꼴 크기, 간격, 모서리), 컴포넌트의 모양
- 분기점별로 무엇이 어떻게 바뀌는지(단 수, 숨김/표시 대상, 여백 크기)
- 분기점 추가(예: 특정 화면만 `max-width: 900px` 추가)
- 7. 피그마 변환 세부, 12-5 테이블 세부(정렬, 폭, 줄바꿈, 표 안 세로 스크롤 허용 여부)
- 12-1 공통 클래스 재사용: 그 화면에만 있는 디자인은 화면 CSS에 따로 만들 수 있다

**화면별 설정 파일**
- 화면마다 `specs/ods-27-[화면이름].md` 파일을 둘 수 있다. 해당 화면 작업 전 이 파일이 있으면 반드시 먼저 읽는다.
- 우선순위: [A] 절대 규칙 > 화면별 설정 파일 > 이번 요청의 사용자 지시 > [B] 기본값.
  단, 사용자가 이번 요청에서 화면별 설정 파일과 다르게 지시하면 그 지시를 따르고 설정 파일도 고칠지 묻는다.
- 그 화면에만 쓰는 색상·크기는 공통 CSS가 아니라 화면 CSS 상단 주석에 따로 적고 그 값을 쓴다.
- `specs/` 폴더는 작업용 문서이며 운영 앱에 반영하지 않는다.

**시안이 [A] 절대 규칙과 충돌할 때**
- 몰래 어기거나, 몰래 시안을 바꾸지 않는다.
- 코드를 쓰기 전에 충돌 내용, 이유, 호환되는 대안 1~2개를 사용자에게 알리고 선택을 기다린다.
  (예: 배경 흐림 효과 → 반투명 배경색, 첫 열 고정 표 → 고정 열 표 + 스크롤 표 분리)
- 사용자가 고른 대안은 해당 화면의 `specs` 파일 "승인된 대안" 항목에 기록한다.

---

## 0. 지원 대상 (모든 판단의 기준)

- iOS 9 이상 Safari / WKWebView(UIWebView 포함)
- Android 4.4 이상 시스템 WebView (Chromium 30 기반)
- 최신 Chrome, Safari, Edge, Samsung Internet
- 위 대상 중 하나라도 지원하지 않는 문법·속성·API는 사용하지 않는다.
- 애매하면 쓰지 않는다. "아마 될 것" 수준의 기술은 금지로 간주한다.

## 1. 기술 스택

- 순수 HTML5, CSS3, Vanilla JS(ES5)만 사용한다.
- 금지: React, Vue, Angular, jQuery, Tailwind, Bootstrap, Sass/SCSS/Less, TypeScript,
  npm 패키지, 번들러(Webpack, Vite 등), 트랜스파일러(Babel 등), 빌드 단계가 필요한 모든 것.
- 외부 CDN, 외부 웹폰트 URL, 외부 스크립트를 불러오지 않는다. 모든 리소스는 프로젝트 내부 파일로 둔다
  (금융권 보안 정책 및 오프라인·폐쇄망 대응).
- 인라인 style 속성과 인라인 이벤트(onclick="...")는 사용하지 않는다.
- 이 작업은 운영 중인 앱의 일부 메뉴 수정이다. 기존 파일(접두어 `ods-27-`이 없는 파일)은
  사용자가 명시적으로 지시하지 않는 한 수정·이동·삭제하지 않는다.

## 2. CSS 레이아웃

- `display: grid`, `display: inline-grid`, 모든 grid 관련 속성을 사용하지 않는다.
- `gap`, `row-gap`, `column-gap`을 사용하지 않는다 (flex에서도 금지).
- 레이아웃은 `display: flex` + `margin` / `padding`으로만 구성한다.
  - 요소 사이 간격: 자식에 margin을 주고, 마지막 요소는 `:last-child`로 margin을 0으로 만든다.
  - 여러 줄 카드 목록: 부모에 음수 margin, 자식에 padding을 주는 방식으로 간격을 만든다.
- flex 관련 속성은 항상 `-webkit-` 접두사를 표준 속성 앞에 함께 쓴다.
  ```css
  .row {
      display: -webkit-flex;
      display: flex;
      -webkit-flex-wrap: wrap;
      flex-wrap: wrap;
      -webkit-align-items: center;
      align-items: center;
  }
  .row__item {
      -webkit-flex: 1 1 0%;
      flex: 1 1 0%;
      min-width: 0;
  }
  ```
- `flex: 1`처럼 축약 한 값만 쓰지 않고 `flex: 1 1 0%`처럼 세 값을 모두 쓴다.
- 말줄임이 필요한 flex 자식에는 `min-width: 0`을 준다.
- `transform`, `transition`, `animation`, `@keyframes`, `user-select`, `appearance`도
  `-webkit-` 접두사를 함께 쓴다.
- 박스 모델은 최상위 래퍼 범위 안에서만 통일한다.
  ```css
  .ods-27-wrap,
  .ods-27-wrap *,
  .ods-27-wrap *:before,
  .ods-27-wrap *:after {
      -webkit-box-sizing: border-box;
      box-sizing: border-box;
  }
  ```

## 3. 사용 금지 CSS

- 함수/단위: `clamp()`, `min()`, `max()`, `var(--*)`(CSS 변수), `env()`, `dvh`, `svh`, `lvh`,
  `vmin`, `vmax`, `ch`, `rem`.
- 속성: `aspect-ratio`, `inset`, `position: sticky`, `object-fit`, `object-position`,
  `backdrop-filter`, `filter`, `mix-blend-mode`, `clip-path`, `scroll-snap-*`, `scroll-behavior`,
  `overscroll-behavior`, `display: contents`, `will-change`, `contain`, `place-*`,
  논리 속성(`margin-inline`, `padding-block`, `inset-inline` 등).
- 선택자: `:is()`, `:where()`, `:has()`, `:focus-visible`, `:focus-within`, `::marker`.
- 문법: `@supports`, `@layer`, `@container`, CSS 중첩(nesting),
  미디어쿼리 범위 문법(`(width <= 1024px)`), 8자리/4자리 HEX 색상(`#RRGGBBAA`).
- 허용 단위: `px`, `%`, `em`(글자 크기 비례가 필요할 때만), `vh`/`vw`(아래 제한 준수).
- `vh`/`vw` 제한: 화면 전체 높이는 `100vh` 대신
  `html, body { height: 100%; }` 후 `%`로 잡는다. iOS 주소창, 키보드가 올라올 때
  vh가 틀어지므로 vh/vw는 레이아웃 핵심 높이에 쓰지 않는다.
- `calc()`는 꼭 필요할 때만, 더하기/빼기만 쓰고 연산자 앞뒤에 공백을 두며,
  바로 앞 줄에 calc 없는 대체값을 먼저 선언한다.
  ```css
  .box { width: 90%; width: -webkit-calc(100% - 40px); width: calc(100% - 40px); }
  ```
- CSS 변수를 대신해 공통 CSS 최상단 주석에 색상, 글꼴 크기, 간격 표(디자인 토큰)를 적고
  모든 값은 그 표의 값을 그대로 쓴다.

## 4. 반응형 분기점

- 기본 스타일 = 태블릿 가로 (1024px 이상). 미디어쿼리 밖에 작성한다.
- 다음 두 분기점을 반드시 포함하고, 이 순서로 기본 스타일 뒤에 작성한다.
  ```css
  /* 태블릿 세로 등: 768px ~ 1023px */
  @media screen and (max-width: 1023px) { }

  /* 소형 태블릿 및 그 이하: 767px 이하 */
  @media screen and (max-width: 767px) { }
  ```
  - `max-width: 1024px`을 쓰면 정확히 1024px인 iPad 가로 화면이 기본 스타일이 아닌 축소 스타일을
    받으므로 1023px / 767px를 쓴다.
- 미디어쿼리는 `px` 단위의 `max-width`만 사용한다. 범위 문법과 `em` 단위 분기점은 쓰지 않는다.
- 새로 만드는 독립 HTML 문서(`ods-27-*.html`)의 `<head>`에만 다음을 넣는다.
  기존 페이지에 화면 일부를 끼워 넣는 경우에는 `<head>`와 meta 태그를 건드리지 않는다.
  ```html
  <meta charset="UTF-8">
  <meta http-equiv="X-UA-Compatible" content="IE=edge">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="format-detection" content="telephone=no">
  ```
- 글자 크기 자동 확대 방지는 `.ods-27-wrap { -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }`처럼
  래퍼에 넣는다. `html`, `body`에는 스타일을 주지 않는다.
- 레이아웃 컨테이너 폭은 `%`로, 컴포넌트 내부 치수는 피그마의 `px` 값으로 쓴다.
- 고해상도 이미지 분기에는 `(-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi)`를 함께 쓴다.

## 5. JavaScript: ES5만 사용

- 변수/함수: `var`, `function`만 사용한다.
- 금지 문법: `let`, `const`, 화살표 함수, 템플릿 리터럴(백틱), `class`, 구조 분해, 전개 연산자(`...`),
  기본 매개변수, `for...of`, `async`/`await`, 제너레이터, `import`/`export`,
  `<script type="module">`, 옵셔널 체이닝(`?.`), 널 병합(`??`), 지수 연산자(`**`),
  객체 리터럴 단축 속성/메서드, 객체·배열 끝 쉼표(trailing comma).
- 금지 API: `Promise`, `fetch`, `Map`, `Set`, `WeakMap`, `Symbol`, `Array.from`, `Array.of`,
  `Array.prototype.includes/find/findIndex/fill`, `Object.assign/entries/values`,
  `String.prototype.includes/startsWith/endsWith/repeat/padStart`, `NodeList.prototype.forEach`,
  `Element.closest`, `Element.matches`(접두사 없이), `new CustomEvent()`, `IntersectionObserver`,
  `ResizeObserver`, Pointer Events, `element.append/prepend/remove()`, `dataset`에 대한 의존.
- 대체 방법:
  - 통신: `XMLHttpRequest` + 콜백 함수.
  - 반복: `for (var i = 0; i < list.length; i++)`.
  - 문자열 조합: `'문자' + 변수 + '문자'`.
  - 포함 여부: `indexOf(...) !== -1`.
  - 요소 삭제: `el.parentNode.removeChild(el)`.
  - 데이터 속성: `getAttribute('data-xxx')`.
- 모든 JS 파일은 IIFE로 감싸고 맨 위에 `'use strict';`를 쓴다.
  전역에는 `window.ODS27` 네임스페이스 객체 하나만 두고, 다른 전역 변수·전역 함수는 만들지 않는다.
  기존 앱의 전역 변수(`window.App` 등)를 덮어쓰거나 수정하지 않는다.
  ```js
  (function (window, document) {
      'use strict';
      var ODS27 = window.ODS27 || {};
      ODS27.ui = ODS27.ui || {};

      ODS27.ui.init = function () {
          var buttons = document.querySelectorAll('.js-ods-27-toggle');
          for (var i = 0; i < buttons.length; i++) {
              buttons[i].addEventListener('click', onToggle, false);
          }
      };

      function onToggle(e) {
          var target = e.currentTarget;
          if (target.className.indexOf('is-active') === -1) {
              target.className += ' is-active';
          } else {
              target.className = target.className.replace(/\s?is-active/g, '');
          }
      }

      window.ODS27 = ODS27;
  })(window, document);
  ```
- `addEventListener`는 세 번째 인자 `false`를 명시하고, 옵션 객체(`{ passive: true }`)는 쓰지 않는다.
- `console.log`는 배포 코드에 남기지 않는다.
- 하이브리드 브리지(네이티브 연동) 함수는 호출 전에 존재 여부를 `typeof ... === 'function'`으로 확인한다.

## 6. HTML / 리소스

- 시맨틱 태그는 쓰되 `<dialog>`, `<template>`, `<slot>`, `<picture>`, `<details>`/`<summary>`에
  기능을 의존하지 않는다.
- 속성 금지: `loading="lazy"`, `inputmode`, `enterkeyhint`, `<img decoding>`.
- `<input type="date">`, `type="color"` 등 기기마다 다르게 보이는 입력 타입은 쓰지 않고,
  필요하면 직접 만든 UI를 쓴다.
- 이미지: PNG, JPG, SVG만 사용한다. WebP, AVIF는 쓰지 않는다.
- 웹폰트: WOFF와 TTF를 함께 제공한다 (WOFF2만 제공하지 않는다).
- 모든 `<img>`에 `alt`를, 모든 폼 요소에 `<label>`을 넣는다 (금융권 웹 접근성 기준).
- 클릭 대상은 `<button type="button">` 또는 `<a>`로 만든다. `<div>`에 click 이벤트를 걸지 않는다.

## 7. 피그마 시안 변환 규칙

- 피그마 Auto Layout의 Gap 값은 `gap`이 아니라 자식 요소의 `margin`으로 옮긴다.
- 피그마 Letter spacing의 `%` 값은 `em`으로 환산한다 (예: -2% → `-0.02em`).
- 피그마 Line height는 `px` 값을 그대로 쓴다.
- 피그마 Effects 중 Background blur는 구현하지 않고 반투명 배경색(`rgba`)으로 대체한다.
- 그림자는 `-webkit-box-shadow`와 `box-shadow`를 함께 쓴다.

## 8. 기존 코드와의 충돌 방지 (접두어 `ods-27`)

- 작업 폴더 구조는 `html/`, `css/`, `js/`, `images/`, `fonts/`, `specs/`(화면별 설정·카탈로그·피그마 추출 수치, 운영 반영 안 함), `tools/`(작업용 도구, 운영 반영 안 함)로 고정한다. 이 외의 새 폴더는 만들지 않는다.
  - HTML → `html/`, CSS → `css/`, JS → `js/`, 이미지 → `images/`, 웹폰트 → `fonts/`
  - HTML에서 리소스는 상대 경로로 연결한다 (예: `../css/ods-27-common.css`).
  - 운영 앱에 반영할 때는 각 파일을 앱의 기존 폴더에 복사하므로, 하위 폴더를 만들지 않는다.
- 새로 만드는 모든 파일 이름은 `ods-27-`로 시작하고, 소문자와 하이픈만 쓴다.
  - 예: `ods-27-common.css`, `ods-27-account.css`, `ods-27-account.js`,
    `ods-27-account.html`, `ods-27-ico-arrow.png`, `ods-27-font.woff`
- 이름 접두어 적용 대상:
  | 대상 | 규칙 | 예 |
  |---|---|---|
  | 파일 | `ods-27-` | `ods-27-common.css` |
  | CSS 클래스 | `ods-27-` + BEM | `.ods-27-card__title--active` |
  | 상태 클래스 | `is-`를 반드시 `ods-27-` 클래스와 함께 사용 | `.ods-27-tab.is-active` |
  | JS 동작용 클래스 | `js-ods-27-` (스타일 지정 금지) | `.js-ods-27-toggle` |
  | ID | `ods-27-` | `#ods-27-modal` |
  | @keyframes | `ods-27-` | `ods-27-fade-in` |
  | JS 전역 | `window.ODS27` 하나만 | `ODS27.account.init()` |
  | localStorage/sessionStorage 키 | `ods27_` | `ods27_lastTab` |
  | 커스텀 이벤트명, data 속성 | `ods-27-` | `data-ods-27-target` |
- 모든 화면은 최상위 요소 `<div class="ods-27-wrap">`로 감싼다.
- 모든 CSS 선택자는 `.ods-27-wrap`으로 시작한다 (미디어쿼리 안도 동일).
  래퍼 초기화(`.ods-27-wrap button` 등)보다 우선순위가 낮으면 컴포넌트 스타일이 지워지기 때문이다.
  - 올바름: `.ods-27-wrap .ods-27-btn--primary { ... }`
  - 틀림: `.ods-27-btn--primary { ... }`
  - 예외: 새 독립 HTML의 `<body class="ods-27-body">`용 `.ods-27-body` 선택자.
- 금지 선택자: `*`, `html`, `body`, 태그 단독 선택자(`a`, `button`, `ul`, `p` 등),
  접두어 없는 클래스 선택자. 태그는 `.ods-27-wrap button`처럼 래퍼 아래에서만 쓴다.
- 기존 앱 CSS가 우리 요소에 스며들 수 있으므로, 컴포넌트는 필요한 속성
  (margin, padding, font-size, line-height, color, border, background, list-style 등)을 직접 명시한다.
- 기존 앱 클래스(접두어 없는 클래스)를 HTML에 가져다 쓰거나 CSS에서 덮어쓰지 않는다.
- `!important`는 사용하지 않는다.
- CSS 파일 구성: `ods-27-common.css`(래퍼 범위 초기화, 디자인 토큰 주석, 공통 컴포넌트) + 화면별 `ods-27-*.css`.

## 9. 작업 절차

1. 해당 화면의 `specs/ods-27-[화면이름].md`가 있으면 먼저 읽는다. 코드를 쓰기 전에 요청된 기능이 [A] 절대 규칙에 걸리는지 확인한다.
2. 걸리면 코드를 쓰기 전에 사용자에게 사유와 대안을 알린다.
3. 코드를 기존 파일에 추가하거나 수정할 때, 해당 파일에 이미 있는 위반 사항을 발견하면 함께 알린다.
4. 파일을 저장하기 전에 아래 자가 점검표를 모두 확인한다.

## 10. 저장 전 자가 점검표

- [ ] 작업 전 `specs/ods-27-catalog.md`와 `html/ods-27-components.html`을 읽었음
- [ ] `specs/figma/`에 해당 화면 JSON이 있으면 그 수치를 그대로 썼음
- [ ] 해당 화면 `specs` 파일의 설정을 반영함 ([A] 절대 규칙과 충돌하는 설정은 없음)
- [ ] `grid`, `gap` 없음
- [ ] `clamp(`, `min(`, `max(`, `var(--`, `dvh`, `rem` 없음
- [ ] flex/transform/transition/animation에 `-webkit-` 접두사 있음
- [ ] 기본 스타일 + `max-width: 1023px` + `max-width: 767px` 분기 존재
- [ ] `let`, `const`, `=>`, 백틱, `class`, `...`, `?.`, `??` 없음
- [ ] `Promise`, `fetch`, `includes(`, `forEach`(NodeList), `closest(`, `Object.assign` 없음
- [ ] 외부 CDN/URL 리소스 없음, 인라인 style/onclick 없음
- [ ] 새 독립 HTML이면 viewport meta 태그 존재, img alt, label 존재
- [ ] 새 파일 이름이 모두 `ods-27-`로 시작
- [ ] 모든 CSS 선택자가 `.ods-27-wrap`으로 시작 (`*`, `html`, `body`, 태그 단독 선택자 없음)
- [ ] JS 전역은 `window.ODS27` 하나뿐, 기존 전역 변수·기존 파일 수정 없음
- [ ] Figma MCP 결과의 React/Tailwind/JSX 코드, 외부 이미지 URL이 남아 있지 않음
- [ ] 공통 디자인은 `ods-27-common.css`의 공통 클래스(+수식어)를 재사용, 화면 CSS에 중복 스타일 없음
- [ ] 웹표준(DOCTYPE, lang, 제목 순서, 중복 ID 없음)과 접근성(alt, label, 포커스, 44px 터치 영역) 준수
- [ ] 공통 페이지 틀(header → subnav → main → bottom)을 쓰고, 위아래 padding은 공통 수식어로만 조절함
- [ ] 같은 디자인에 새 클래스를 만들지 않았고, 이름은 피그마 레이어 이름이 아닌 역할·단어장 기준임
- [ ] 새 컴포넌트·패턴·완성 화면을 카탈로그와 견본 페이지에 반영함
- [ ] 1024px 이상 / 768~1023px / 767px 이하에서 페이지 가로 스크롤·글자 잘림 없음 (긴 표는 `.ods-27-table-scroll` 안에서만 스크롤, 표를 감싼 flex 자식에 `min-width: 0`)

## 11. Figma MCP로 시안을 가져올 때

- Figma MCP 도구(`get_design_context`, `get_screenshot`, `get_metadata`, `get_variable_defs`)가 돌려주는
  코드는 기본이 React + Tailwind다. **이 코드는 참고용 수치 자료로만 쓰고 절대 그대로 붙여 넣지 않는다.**
  반드시 이 문서의 규칙(순수 HTML/CSS, ES5, `ods-27-` 접두어)으로 다시 작성한다.
- 도구를 부를 때 가능하면 "plain HTML + CSS로 달라"고 요청하되, 결과에 섞여 나온
  `className`, Tailwind 클래스, JSX, `var(--*)`, `gap`, `grid`는 모두 변환한다.
- 작업 순서:
  1. `get_screenshot`으로 화면 전체 모습을 먼저 확인한다.
  2. `get_metadata`로 레이어 구조를 파악하고, 화면이 크면 섹션 단위로 나눠 `get_design_context`를 부른다.
  3. `get_variable_defs`로 받은 색상·글꼴·간격 변수는 `var()`로 쓰지 않고, 실제 값(HEX, px)으로 바꿔
     `ods-27-common.css` 상단 디자인 토큰 표에 추가한 뒤 그 값을 쓴다.
  4. 코드를 작성한 뒤 스크린샷과 비교해 간격·글꼴 크기·색상이 시안과 같은지 확인한다.
- 수치는 피그마 값을 그대로 쓴다 (임의로 반올림하거나 "비슷하게" 바꾸지 않는다).
- Auto Layout의 gap, padding → `margin`/`padding`, Fill container → `flex: 1 1 0%` 또는 `%` 폭,
  Hug contents → 폭 지정 없음, Fixed → `px` 폭으로 변환한다.
- 이미지·아이콘:
  - Figma MCP가 주는 이미지 주소(`localhost`, `figma.com` 등 외부 URL)를 코드에 그대로 남기지 않는다.
  - 에셋은 `images/` 폴더에 `ods-27-` 접두어 이름으로 저장하고 상대 경로(`../images/ods-27-*.png`)로 연결한다.
  - 저장할 수 없으면 해당 위치에 `<!-- TODO: images/ods-27-xxx.png 필요 -->` 주석을 남기고 사용자에게 알린다.
- 시안의 프레임 폭이 1024px이면 기본 스타일, 768px 프레임이 따로 있으면 `max-width: 1023px` 분기에 반영한다.
  세로·소형 시안이 없으면 1023px / 767px 분기는 1단 전환 등 합리적인 축소안으로 만들고, 그 내용을 사용자에게 알린다.
- 피그마 레이어 이름이 아니라 화면 의미에 맞는 BEM 클래스명(`ods-27-account__balance`)을 쓴다.

### 11-2. 피그마 추출 수치 파일 (`specs/figma/`) — MCP 대신 쓰는 정확한 수치
- `tools/ods-27-figma-export.py`로 뽑은 `specs/figma/*.json`이 있으면, 그 화면의 치수·색상·글꼴·여백·모서리·그림자는
  **반드시 이 파일의 값을 그대로 쓴다.** 캡처(`specs/figma/img/*.png`)는 모양 확인용이고, 수치는 JSON이 우선이다.
- 어떤 JSON이 어떤 화면인지는 `specs/figma/_index.md`에서 찾는다. 필요한 화면의 JSON만 읽는다.
- JSON의 `name`(레이어 이름)은 클래스·ID 이름에 쓰지 않는다 (규칙 15번).
- 변환 방법:
  - `autoLayout.gap` → 자식 요소의 margin, `autoLayout.padding` 순서는 [위, 오른쪽, 아래, 왼쪽]
  - `sizing` FILL → `flex: 1 1 0%` 또는 `%` 폭, HUG → 폭 지정 없음, FIXED → `box.w` px
  - `box`의 x, y는 간격 계산용이다. `position: absolute`로 좌표를 그대로 옮기지 않고 흐름·flex 배치로 만든다
    (`absolutePosition: true`인 요소만 예외).
  - `effects` 그림자 → `-webkit-box-shadow` + `box-shadow`, 흐림(BLUR) → 규칙 7번대로 반투명 배경색으로 대체
  - `fill`이 `image`인 곳은 `images/`의 `ods-27-` 이미지로 연결하고, 파일이 없으면 TODO 주석을 남긴다.
- JSON의 색상·글꼴 값이 디자인 토큰 표에 없으면 토큰 표에 추가하고 쓴다. `_tokens-summary.md`는 토큰 정리 참고용이다.
- 수치 파일과 캡처가 서로 다르면 수치 파일을 따르고, 차이를 사용자에게 알린다.

## 12. 공통 클래스 재사용과 웹표준·반응형 원칙

### 12-1. 공통 디자인은 하나의 클래스로 만들어 재사용한다
- 새 클래스를 만들기 전에 반드시 `css/ods-27-common.css`를 먼저 읽고, 같거나 비슷한 컴포넌트가 있으면 그것을 쓴다.
- 두 화면 이상에 나오는 디자인(버튼, 입력창, 카드, 탭, 목록, 팝업, 제목, 안내문구, 아이콘 등)은
  `ods-27-common.css`에 공통 클래스 하나로 만들고, 화면 CSS에 같은 스타일을 다시 쓰지 않는다.
- 크기·색상만 다른 변형은 새 클래스를 만들지 않고 BEM 수식어(modifier)로 만든다.
  - 올바름: `ods-27-btn ods-27-btn--primary`, `ods-27-btn ods-27-btn--line ods-27-btn--small`
  - 틀림: `ods-27-account-blue-btn`, `ods-27-transfer-btn2`
- 화면별 CSS(`ods-27-account.css` 등)에는 그 화면에만 있는 배치와 요소만 쓴다.
- 공통 클래스를 화면 CSS에서 덮어써서 모양을 바꾸지 않는다. 다른 모양이 필요하면 공통 CSS에 수식어를 추가한다.
- 공통 CSS에 컴포넌트를 추가하거나 바꾸면, 그 클래스를 쓰는 다른 화면이 깨지지 않는지 확인하고 사용자에게 알린다.
- 같은 선언 묶음이 두 곳 이상에 반복되면 공통 클래스로 합친다.
- 구조(HTML), 표현(CSS), 동작(JS)을 분리한다. 공통 동작(탭, 아코디언, 팝업 등)도 `ods-27-common.js`에 하나로 만들어 재사용한다.

### 12-2. 웹표준 HTML
- 모든 문서는 `<!DOCTYPE html>`, `<html lang="ko">`, `<meta charset="UTF-8">`로 시작한다.
- W3C 마크업 검사기(validator.w3.org)에서 오류가 없도록 작성한다: 태그 닫기, 올바른 중첩, 속성값 따옴표, 중복 ID 금지.
- 의미에 맞는 태그를 쓴다: `header`, `nav`, `main`, `section`, `footer`, 제목은 `h1`~`h6`를 순서대로(단계 건너뛰기 금지).
  목록은 `ul`/`ol`/`li`, 설명 목록은 `dl`/`dt`/`dd`, 표 형태 데이터는 `table`(+ `caption`, `th scope`)을 쓴다.
  레이아웃 목적으로 `table`을 쓰지 않고, 의미 없는 `div` 중첩을 늘리지 않는다.
- 페이지 이동은 `<a href>`, 동작 실행은 `<button type="button">`을 쓴다.

### 12-3. 접근성 (KWCAG 2.2 / 금융권 웹 접근성 기준)
- 의미 있는 이미지는 내용을 설명하는 `alt`, 장식 이미지는 `alt=""`를 쓴다.
- 아이콘만 있는 버튼에는 `.ods-27-blind` 숨김 텍스트로 기능명을 넣는다.
- 글자와 배경의 명도 대비는 4.5:1 이상을 지킨다 (시안 색이 기준 미달이면 사용자에게 알린다).
- 포커스 표시(`outline`)를 없애지 않는다. 디자인상 바꿔야 하면 대체 포커스 스타일을 준다.
- 터치 대상(버튼, 링크)은 가로·세로 44px 이상을 확보한다.
- 탭, 아코디언, 팝업에는 `role`, `aria-selected`, `aria-expanded`, `aria-controls`, `aria-hidden` 등 상태 속성을 맞춰 바꾼다.
- 색상만으로 정보를 구분하지 않는다 (예: 오류는 빨간색 + 문구).

### 12-4. 반응형 원칙
- 페이지 전체(`body`, `.ods-27-wrap`)에는 가로 스크롤이 생기지 않게 한다. 컨테이너는 `%` 폭 + `max-width`로 만들고, 고정 `px` 폭은 작은 부품에만 쓴다.
- 예외: 업무시스템 태블릿 전용이므로, 열이 많은 가로 테이블은 부모 영역 안에서만 가로 스크롤한다 (아래 12-5).
- 이미지는 `max-width: 100%`로 영역을 넘지 않게 한다.
- 글자가 들어가는 영역에 `height`를 고정하지 않는다 (`min-height` 또는 `padding` 사용). 줄바꿈되거나 글자가 커져도 잘리지 않아야 한다.
- 반응형은 같은 HTML 하나에 CSS 미디어쿼리로만 처리한다. 화면 폭별로 HTML을 따로 만들거나, 같은 내용을 두 벌 만들어 숨기고 보이는 방식은 쓰지 않는다.
- JS로 화면 폭을 읽어 레이아웃을 바꾸지 않는다 (CSS 미디어쿼리로 해결).
- 1024px 이상, 768~1023px, 767px 이하 세 구간 모두에서 깨짐이 없는지 확인한다.

### 12-5. 가로로 긴 테이블 (부모 영역 안 가로 스크롤)
- 열이 많아 화면 폭에 다 들어가지 않는 표는 열을 숨기거나 글자를 줄이거나 세로로 쌓지 않는다.
  표를 공통 클래스 `.ods-27-table-scroll`로 감싸서 그 안에서만 가로 스크롤한다.
  ```html
  <div class="ods-27-table-scroll" tabindex="0" role="region" aria-label="거래내역 표, 좌우로 스크롤">
      <table class="ods-27-table ods-27-table--w1400">
          <caption class="ods-27-blind">거래내역</caption>
          <thead><tr><th scope="col">거래일</th> ... </tr></thead>
          <tbody><tr><td>2026.12.20</td> ... </tr></tbody>
      </table>
  </div>
  ```
- **중요**: `.ods-27-table-scroll`의 조상 중 flex 자식(예: 좌측 메뉴 + 우측 본문의 본문 영역)에는 반드시 `min-width: 0`을 준다.
  없으면 flex 자식이 표 폭만큼 늘어나 페이지 전체에 가로 스크롤이 생긴다.
- 스크롤 래퍼와 그 조상에 `overflow: hidden`을 걸어 문제를 가리지 않는다. 원인(`min-width: 0` 누락)을 고친다.
- 표 안 가로 스크롤 터치를 막는 JS(`touchmove`의 `preventDefault`, 좌우 스와이프로 탭·페이지 전환)를 표 영역에 걸지 않는다.
- 스크롤 래퍼에는 `overflow-x: auto`와 `-webkit-overflow-scrolling: touch`(구형 iOS 관성 스크롤)를 함께 쓴다.
  (공통 CSS의 `.ods-27-table-scroll`에 이미 들어 있으므로 화면 CSS에 다시 쓰지 않는다.)
- 표의 최소 폭은 `min-width` px로 정하고, 표마다 필요한 폭은 공통 수식어(`.ods-27-table--w1200`, `--w1400`, `--w1600`)로 지정한다.
  맞는 폭이 없으면 화면 CSS에 `.ods-27-wrap .ods-27-account__table { min-width: 1800px; }`처럼 추가한다.
- 셀 내용은 줄바꿈하지 않는다(`white-space: nowrap`). 긴 문장 셀만 수식어로 줄바꿈을 허용한다.
- 스크롤 래퍼에는 `tabindex="0"`, `role="region"`, `aria-label`을 넣어 키보드·스크린리더 사용자도 스크롤할 수 있게 한다.
- 표에는 `caption`(숨김 가능)과 `th scope="col"`/`scope="row"`를 넣는다.
- 세로 스크롤은 페이지가 담당한다. 표 래퍼에 `height`/`max-height`를 주어 이중 세로 스크롤을 만들지 않는다
  (사용자가 요청한 경우만 예외).
- 첫 열 고정이 필요해도 `position: sticky`는 금지다. 고정 열이 필요하면 구현 방식을 먼저 사용자에게 확인한다.
- 숫자(금액, 건수) 열은 오른쪽 정렬(`.ods-27-table__num`), 날짜·상태 등은 가운데 정렬을 기본으로 한다.

## 13. 컴포넌트·패턴 카탈로그와 화면설계서 기반 신규 화면

### 13-1. 기준은 대화가 아니라 파일이다
- AI는 이전 대화를 기억하지 못한다. 디자인 기준은 아래 두 파일에만 기록하고, 모든 화면 작업 전에 반드시 먼저 읽는다.
  - `specs/ods-27-catalog.md`: 컴포넌트 목록, 레이아웃 패턴 목록, 완성 화면 목록 (글로 된 기준표)
  - `html/ods-27-components.html`: 모든 컴포넌트·패턴의 실제 견본 (눈으로 보는 기준)
- 두 파일과 `css/ods-27-common.css`가 서로 어긋나면 작업 전에 사용자에게 알린다.

### 13-2. 카탈로그는 작업할 때마다 갱신한다
- 공통 컴포넌트를 추가·수정하면 같은 작업 안에서 `ods-27-common.css`, `ods-27-components.html` 견본, `ods-27-catalog.md` 컴포넌트 표를 함께 고친다.
- 피그마 화면을 코딩하다 새 레이아웃 패턴(예: 좌측 메뉴+본문, 조회조건+결과표, 2단 카드, 상세 정보 dl 목록, 입력 폼 단계형)이 나오면
  공통 클래스로 만들고 카탈로그 "레이아웃 패턴" 표에 이름, 구조, 클래스, 대표 화면을 추가한다.
- 화면을 완성하면 카탈로그 "화면 목록" 표에 파일명, 화면 유형, 영역 구성, 출처(피그마 프레임 / 화면설계서 페이지), 사용한 패턴, 상태를 추가한다.
  화면 유형은 카탈로그 "화면 유형별 대표 화면" 표의 유형 이름 중에서 고르고, 새 유형이면 그 표에도 추가한다.
  이 기록이 나중에 화면설계서 기반 화면을 만들 때 비슷한 화면을 찾는 기준이 되므로 빠뜨리지 않는다.
- 그 화면에만 쓰이는 요소는 카탈로그에 올리지 않는다. 두 화면 이상에서 쓰이면 공통으로 올린다.

### 13-3. 화면설계서로 새 화면을 만들 때 (기존 화면 검토 우선)
새 화면을 만들기 전에 항상 지금까지 만든 화면과 카탈로그를 먼저 검토한다.
쓸 수 있는 것이 있으면 재사용하고, 쓸 수 있는 것이 없을 때만 새로 만든다.

1. **비슷한 기존 화면을 먼저 찾는다**
   - 화면설계서를 영역(상단, 조회조건, 결과 목록/표, 상세 정보, 입력 폼, 버튼 영역, 팝업 등)으로 나눈다.
   - `specs/ods-27-catalog.md`의 "화면 유형별 대표 화면"과 "화면 목록"에서 화면 유형·영역 구성이 비슷한 기존 화면을 1~3개 고른다.
   - 고른 화면의 실제 HTML/CSS 파일을 열어 읽고, 그 구조와 클래스를 따라 만든다.
2. **영역마다 재사용 → 조합 → 신규 순서로 판단한다**
   - 재사용: 기존 화면·카탈로그의 패턴과 컴포넌트를 그대로 쓸 수 있으면 그대로 쓴다.
   - 조합: 그대로는 안 맞지만 기존 컴포넌트를 조합하거나 기존 수식어(modifier)를 붙여 표현할 수 있으면 그렇게 한다.
   - 신규: 위 두 방법으로 표현할 수 없을 때만 새로 만든다.
3. **새로 만들 때의 원칙**
   - 기존 디자인 토큰(색상·글꼴·간격·모서리)과 기존 컴포넌트의 모양·크기 체계를 따른다. 새 색상이나 임의 크기를 만들지 않는다.
   - 가장 가까운 기존 컴포넌트를 바탕으로 수식어를 추가하는 방식을 우선한다 (완전히 새로운 클래스는 마지막 수단).
   - 두 화면 이상에서 쓰일 수 있는 것은 `ods-27-common.css`에 공통으로 만들고, 견본 페이지와 카탈로그에 추가한다.
   - 응답에서 무엇을 새로 만들었는지, 왜 기존 것으로 안 됐는지 짧게 설명한다.
4. **설계서의 글자와 구성은 그대로**
   - 화면명, 항목명, 버튼명, 안내문구, 오류문구, 항목 순서를 임의로 바꾸거나 빼지 않는다.
   - 설계서에 값이 없는 데이터(금액, 날짜, 이름)는 예시값으로 넣고 `<!-- 예시값 -->` 주석을 단다.
   - 업무 규칙(입력 검증, 조건별 표시, 팝업 흐름) 중 화면 처리 범위가 불분명하면 물어본다.
5. **결과 보고와 표시**
   - 작업이 끝나면 응답 맨 앞에 "영역 → 참고한 기존 화면 → 사용 방식(재사용 / 조합 / 신규) → 패턴·컴포넌트" 표를 보여준다.
   - 파일 맨 위에 `<!-- 출처: 화면설계서 [문서명] p.[쪽] / 참고 화면: [파일명] / 디자인 검토 필요 -->`를 넣는다.
   - 카탈로그 "화면 목록"에 화면 유형과 함께 추가하고 상태를 "설계서 기반-검토 필요"로 적는다.
     새로 만든 컴포넌트·패턴은 카탈로그에 "신규(설계서 기반)"로 표시해 디자이너가 확인할 수 있게 한다.


## 14. 공통 페이지 틀 (상단 메뉴 · 메인 컨텐츠 · 하단 버튼 영역)

### 14-1. 모든 화면은 같은 틀을 쓴다
```html
<div class="ods-27-wrap">
    <header class="ods-27-header">상단 메뉴 (모든 화면 공통)</header>
    <nav class="ods-27-subnav" aria-label="서브메뉴">서브메뉴 (있는 화면만)</nav>
    <!-- (선택) 탭·단계 표시 영역 -->
    <main class="ods-27-main">메인 컨텐츠</main>
    <div class="ods-27-bottom">하단 버튼 영역 (없는 화면은 생략)</div>
</div>
```
- 순서와 태그를 화면마다 바꾸지 않는다. 서브메뉴·탭·하단 버튼 영역은 없는 화면에서만 생략할 수 있다.
- 상단 메뉴의 마크업(메뉴 항목, 순서, 아이콘)은 모든 화면에서 같다. 현재 메뉴는 `is-active`로만 표시한다.
- 서브메뉴는 디자인이 같으면 모든 화면에서 공통 클래스 `.ods-27-subnav` 하나만 쓴다. 메뉴 항목 글자와 개수만 화면마다 다르다.
  디자인이 실제로 다른 서브메뉴가 있으면 새 클래스가 아니라 수식어(`.ods-27-subnav--xxx`)로 추가한다.
- 틀 클래스(`.ods-27-header`, `.ods-27-subnav`, `.ods-27-main`, `.ods-27-bottom`)의 스타일은 `ods-27-common.css`의 "[페이지 틀]" 블록에서만 정의한다.
  화면 CSS에서 틀 클래스의 padding, margin, 배경, 높이를 덮어쓰지 않는다.

### 14-2. 위아래 padding 차이는 공통 수식어로만
- 화면마다 메인 컨텐츠·하단 버튼 영역의 위아래 padding이 조금씩 다를 수 있다. 이것은 공통 수식어로만 조절한다.
  - 메인: `.ods-27-main--pt0/8/16/24/32/40`, `.ods-27-main--pb0/8/16/24/32/40`
  - 하단: `.ods-27-bottom--pt0/8/16/24/32/40`, `.ods-27-bottom--pb0/8/16/24/32/40`
  - 예: `<main class="ods-27-main ods-27-main--pt16 ods-27-main--pb32">`
- 피그마 값이 목록에 없으면 임의 값을 화면 CSS에 쓰지 말고, "[페이지 틀]" 블록에 같은 이름 규칙으로 수식어를 추가하고 카탈로그에 기록한다.
- 좌우 padding은 분기점(1023px, 767px)에서 공통 CSS가 자동으로 조절하므로 화면에서 건드리지 않는다.

### 14-3. 하단 버튼 영역 고정 여부
- 기본은 고정하지 않는다(내용 끝에 이어서 표시).
- 시안이 화면 하단 고정이면 `position: fixed`를 쓰기 전에 사용자에게 확인한다.
  구형 iOS에서 입력창 키보드가 올라올 때 고정 영역이 어긋나는 문제가 있기 때문이다.

## 15. 이름 짓기: 같은 디자인은 같은 클래스, 이름은 디자인과 역할 기준

### 15-1. 같은 디자인은 같은 클래스
- 새 클래스를 만들기 전에 `ods-27-common.css`, 카탈로그, 기존 화면 CSS에서 같은 디자인이 이미 있는지 먼저 찾는다.
  모양(크기, 색상, 글꼴, 여백, 테두리)이 같으면 기존 클래스를 쓴다. 화면이 달라도 새 클래스를 만들지 않는다.
- 조금만 다르면(색상만, 크기만) 기존 클래스에 수식어를 추가한다.
- 클래스 이름에 화면 이름을 넣지 않는다. 화면 이름은 그 화면에만 있는 배치용 클래스에만 쓴다.
  - 올바름: `.ods-27-subnav`, `.ods-27-card--line`
  - 틀림: `.ods-27-account-subnav`, `.ods-27-loan-card`, `.ods-27-card2`, `.ods-27-new-btn`
- 작업 중 같은 디자인에 다른 클래스가 이미 두 개 이상 있는 것을 발견하면, 하나로 합칠 것을 사용자에게 알린다.

### 15-2. 피그마 레이어 이름은 믿지 않는다
- 피그마 레이어·프레임·컴포넌트 이름은 잘못 들어간 경우가 많다. HTML 태그, 클래스, ID 이름을 레이어 이름에서 가져오지 않는다.
  (예: 레이어 이름이 `Frame 123`, `Group 45`, `Rectangle`, `복사본`, `btn_final2`, 실제와 다른 이름이어도 무시한다.)
- 디자인(모양과 위치)과 화면설계서의 의미를 보고 그 요소가 무엇인지 판단해서 이름을 짓는다.
- 카탈로그의 "피그마 이름" 열은 찾아보기용 참고 정보일 뿐이다. 클래스 이름은 역할 기준으로 정한다.

### 15-3. 웹표준 태그 선택
- 요소의 역할에 맞는 태그를 쓴다: 상단 메뉴 `header`, 메뉴 목록 `nav` + `ul`/`li`/`a`, 본문 `main`, 구역 `section` + 제목 `h2`~`h4`,
  목록 `ul`/`ol`, 정보 쌍 `dl`/`dt`/`dd`, 표 데이터 `table`, 입력 `form`/`label`/`input`/`select`/`textarea`, 동작 `button`, 이동 `a`.
- 레이어가 사각형·그룹이어도 실제 역할이 버튼이면 `button`, 제목이면 `h*`, 목록이면 `ul`로 만든다.

### 15-4. 클래스 이름 단어장
- 영어 소문자와 하이픈만 쓴다. 한글 로마자(`gyejwa`), 의미 없는 번호(`box1`), 피그마 자동 이름은 쓰지 않는다.
- 형식: `ods-27-[블록]__[요소]--[수식어]` (BEM). 블록·요소에는 아래 단어를 우선 쓰고, 없을 때만 의미가 분명한 영어 단어를 추가한다.

| 구분 | 단어 |
|---|---|
| 틀 | `header`, `subnav`, `main`, `bottom`, `section`, `container` |
| 메뉴·탭 | `menu`, `subnav`, `tab`, `step` |
| 묶음 | `card`, `list`, `item`, `group`, `box`, `cols` |
| 글자 | `title`, `subtitle`, `desc`, `label`, `value`, `text`, `notice`, `badge` |
| 입력 | `form`, `field`, `input`, `select`, `check`, `radio`, `textarea`, `search` |
| 동작 | `btn`, `link`, `toggle` |
| 데이터 | `table`, `info`(dl 정보 목록), `amount`, `date` |
| 레이어 | `popup`, `dim`, `toast` |
| 수식어 | 색·종류 `--primary` `--line` `--text`, 크기 `--small` `--large`, 배치 `--left` `--right` `--center` |
| 상태 | `is-active`, `is-disabled`, `is-error`, `is-open` (수식어가 아니라 상태 클래스로) |

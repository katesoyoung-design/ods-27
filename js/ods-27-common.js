/* ==========================================================================
   ods-27-common.js
   - ES5 전용 (var, function만 사용 / let, const, =>, 백틱, Promise, fetch 금지)
   - 전역에는 window.ODS27 하나만 둔다.
   ========================================================================== */
(function (window, document) {
    'use strict';

    var ODS27 = window.ODS27 || {};

    /* ----------------------------------------------------------------------
       1. 클래스 유틸 (classList 대신 className 사용)
       ---------------------------------------------------------------------- */
    ODS27.util = {
        hasClass: function (el, name) {
            if (!el || !el.className) {
                return false;
            }
            return (' ' + el.className + ' ').indexOf(' ' + name + ' ') !== -1;
        },

        addClass: function (el, name) {
            if (el && !ODS27.util.hasClass(el, name)) {
                el.className = el.className ? el.className + ' ' + name : name;
            }
        },

        removeClass: function (el, name) {
            var result;
            if (el && ODS27.util.hasClass(el, name)) {
                result = (' ' + el.className + ' ').replace(' ' + name + ' ', ' ');
                el.className = result.replace(/^\s+|\s+$/g, '');
            }
        },

        toggleClass: function (el, name) {
            if (ODS27.util.hasClass(el, name)) {
                ODS27.util.removeClass(el, name);
            } else {
                ODS27.util.addClass(el, name);
            }
        },

        /* Element.closest 대체 */
        closestByClass: function (el, name) {
            while (el && el.nodeType === 1) {
                if (ODS27.util.hasClass(el, name)) {
                    return el;
                }
                el = el.parentNode;
            }
            return null;
        },

        /* NodeList.forEach 대체 */
        each: function (list, callback) {
            var i;
            for (i = 0; i < list.length; i++) {
                callback(list[i], i);
            }
        },

        on: function (el, type, handler) {
            if (el && el.addEventListener) {
                el.addEventListener(type, handler, false);
            }
        }
    };

    /* ----------------------------------------------------------------------
       2. 통신 (fetch, Promise 대신 XMLHttpRequest + 콜백)
       ---------------------------------------------------------------------- */
    ODS27.ajax = function (options) {
        var xhr = new XMLHttpRequest();
        var method = options.method || 'GET';
        var data = options.data ? JSON.stringify(options.data) : null;

        xhr.open(method, options.url, true);
        xhr.setRequestHeader('Content-Type', 'application/json; charset=UTF-8');
        xhr.timeout = options.timeout || 15000;

        xhr.onreadystatechange = function () {
            var res;
            if (xhr.readyState !== 4) {
                return;
            }
            if (xhr.status >= 200 && xhr.status < 300) {
                try {
                    res = JSON.parse(xhr.responseText);
                } catch (e) {
                    res = xhr.responseText;
                }
                if (typeof options.success === 'function') {
                    options.success(res);
                }
            } else if (typeof options.error === 'function') {
                options.error(xhr.status, xhr);
            }
        };

        xhr.ontimeout = function () {
            if (typeof options.error === 'function') {
                options.error('timeout', xhr);
            }
        };

        xhr.send(data);
    };

    /* ----------------------------------------------------------------------
       3. 네이티브 브리지 호출 (앱의 실제 브리지 이름으로 교체할 것)
       ---------------------------------------------------------------------- */
    ODS27.callNative = function (action, params) {
        var bridge = window.NativeBridge; /* TODO: 운영 앱의 브리지 객체명으로 교체 */
        if (bridge && typeof bridge.postMessage === 'function') {
            bridge.postMessage(JSON.stringify({ action: action, params: params || {} }));
            return true;
        }
        return false;
    };

    /* ----------------------------------------------------------------------
       4. 공통 UI: 탭
       마크업: .ods-27-tab > button.ods-27-tab__btn.js-ods-27-tab[data-ods-27-target="패널ID"]
       ---------------------------------------------------------------------- */
    ODS27.tab = {
        init: function () {
            var tabs = document.querySelectorAll('.js-ods-27-tab');
            ODS27.util.each(tabs, function (btn) {
                ODS27.util.on(btn, 'click', ODS27.tab.onClick);
            });
        },

        onClick: function (e) {
            var btn = e.currentTarget;
            var group = ODS27.util.closestByClass(btn, 'ods-27-tab');
            var targetId = btn.getAttribute('data-ods-27-target');
            var buttons;
            var panel;

            if (!group || !targetId) {
                return;
            }

            buttons = group.querySelectorAll('.js-ods-27-tab');
            ODS27.util.each(buttons, function (item) {
                var id = item.getAttribute('data-ods-27-target');
                var itemPanel = document.getElementById(id);
                ODS27.util.removeClass(item, 'is-active');
                item.setAttribute('aria-selected', 'false');
                if (itemPanel) {
                    ODS27.util.removeClass(itemPanel, 'is-active');
                }
            });

            panel = document.getElementById(targetId);
            ODS27.util.addClass(btn, 'is-active');
            btn.setAttribute('aria-selected', 'true');
            if (panel) {
                ODS27.util.addClass(panel, 'is-active');
            }
        }
    };

    /* ----------------------------------------------------------------------
       5. 초기화
       ---------------------------------------------------------------------- */
    ODS27.init = function () {
        ODS27.tab.init();
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', ODS27.init, false);
    } else {
        ODS27.init();
    }

    window.ODS27 = ODS27;
})(window, document);

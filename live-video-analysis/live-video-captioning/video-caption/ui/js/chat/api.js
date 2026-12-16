/**
 * Base URL for the RAG chat/model API, served by a separate container/port.
 */
const ChatApi = (function () {
    let baseUrl = '';

    function configure(url) {
        baseUrl = url || '';
    }

    function url(path) {
        return `${baseUrl}${path}`;
    }

    return { configure, url };
})();

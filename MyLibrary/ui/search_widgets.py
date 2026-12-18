# -*- coding: utf-8 -*-
"""Persian-aware prefix search for editable entity selectors."""
from PyQt5.QtCore import Qt, QSortFilterProxyModel
from PyQt5.QtWidgets import QCompleter, QComboBox


def normalize_search_text(value):
    text = str(value or "").strip().casefold()
    return (text.replace("ي", "ی").replace("ى", "ی")
                .replace("ك", "ک").replace("ۀ", "ه")
                .replace("ة", "ه").replace("\u200c", "")
                .replace("\u0640", ""))


class PersianPrefixProxy(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.query = ""
        self.setDynamicSortFilter(True)

    def set_query(self, value):
        self.query = normalize_search_text(value)
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row, source_parent):
        if not self.query:
            return True
        index = self.sourceModel().index(source_row, 0, source_parent)
        label = self.sourceModel().data(index, Qt.DisplayRole)
        return normalize_search_text(label).startswith(self.query)


def attach_persian_prefix_search(combo):
    """Show every matching option while typing; keep original item data intact."""
    if not isinstance(combo, QComboBox):
        return combo
    combo.setEditable(True)
    combo.setInsertPolicy(QComboBox.NoInsert)
    combo.setMaxVisibleItems(18)
    combo.lineEdit().setAlignment(Qt.AlignRight)
    proxy = PersianPrefixProxy(combo)
    proxy.setSourceModel(combo.model())
    completer = QCompleter(proxy, combo)
    completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
    completer.setCaseSensitivity(Qt.CaseInsensitive)
    completer.setMaxVisibleItems(18)
    combo.setCompleter(completer)

    def update_matches(text):
        proxy.set_query(text)
        if str(text).strip():
            completer.complete()

    def choose_match(text):
        index = combo.findText(str(text), Qt.MatchFixedString)
        if index >= 0:
            combo.setCurrentIndex(index)

    combo.lineEdit().textEdited.connect(update_matches)
    completer.activated[str].connect(choose_match)
    combo._persian_search_proxy = proxy
    combo._persian_search_completer = completer
    return combo

from typing import List
from framebuffer import FrameBuffer
from pages.page import Page
from pages.page_ezines_articles import ArticleEntry, load_articles
from components.component_label import ComponentLabel
from components.component_pageable_textarea import ComponentTextAreaPageable
from components.sequence import Sequence
from config import HEIGHT
from mylogger import myLogger
from utils import get_selection_key, parse_selection_key


class PageEzinesArticlesList(Page):
    """Compact list of all articles in a selected issue"""

    def __init__(self, framebuffer: FrameBuffer, name: str):
        super().__init__(framebuffer, name)

        self.articles_per_page = 20

        # Issue data (from pageInput)
        self.zine_id = None
        self.zine_name = ""
        self.zine_about = {}
        self.issue_id = None
        self.issue_num = 0
        self.issue_path = ""
        self.release_date = ""
        self.editor = ""

        self.articles: List[ArticleEntry] = []

        self.c_title = ComponentLabel(
            framebuffer, 0, 0, self.framebuffer.width, "Articles", center=True
        )

        self.textarea_list = ComponentTextAreaPageable(
            framebuffer,
            0,
            2,
            self.framebuffer.width,
            HEIGHT - 2,
            "",
            entries_per_page=self.articles_per_page,
            info_text="←→ [nr]"
        )

        self.components.append(self.c_title)
        self.components.append(self.textarea_list)

    def Initial(self):
        pageInput = self.get_page_input_once()
        if pageInput:
            self.zine_id = pageInput.get("zine_id")
            self.zine_name = pageInput.get("zine_name", "")
            self.zine_about = pageInput.get("zine_about", {})
            self.issue_id = pageInput.get("issue_id")
            self.issue_num = pageInput.get("issue_num", 0)
            self.issue_path = pageInput.get("issue_path", "")
            self.release_date = pageInput.get("release_date", "")
            self.editor = pageInput.get("editor", "")
            self.textarea_list.page_current_page = 0

        self.articles = load_articles(self.issue_path)
        self._update_screen()

    def KeyPressed(self, keys: Sequence):
        if keys.length() == 1:
            rel_id = parse_selection_key(keys.valeurs[0])
            if rel_id is not None:
                self._select_article(rel_id)
                return

        if keys.egale(Sequence('r')):
            self.articles = load_articles(self.issue_path)
            self._update_screen()
            return

        super().KeyPressed(keys)

    def _select_article(self, rel_id: int):
        """Open the article viewer (left/right between articles) at the chosen article"""
        abs_id = self.textarea_list.rel_page_offset_to_abs_id(rel_id, len(self.articles))
        if abs_id == -1:
            return

        myLogger.log(f"Selected article: {self.articles[abs_id].metadata.get('title', 'Unknown')}")

        pageInput = {
            "zine_id": self.zine_id,
            "zine_name": self.zine_name,
            "zine_about": self.zine_about,
            "issue_id": self.issue_id,
            "issue_num": self.issue_num,
            "issue_path": self.issue_path,
            "release_date": self.release_date,
            "editor": self.editor,
            "start_index": abs_id
        }
        if self.pageManager is not None:
            self.pageManager.set_current_page("EzinesArticles", pageInput)

    def _update_screen(self):
        zine_display_name = self.zine_about.get('name', self.zine_name)
        self.c_title.set_text(f"{zine_display_name} #{self.issue_num}")

        width = self.framebuffer.width
        total = len(self.articles)
        total_pages = max(1, (total + self.articles_per_page - 1) // self.articles_per_page)
        all_pages = []

        for page_num in range(total_pages):
            start = page_num * self.articles_per_page
            end = min(start + self.articles_per_page, total)
            lines = []
            for rel, i in enumerate(range(start, end), start=1):
                title = str(self.articles[i].metadata.get('title', 'Unknown'))
                line = f"[{get_selection_key(rel)}] {title}"
                lines.append(line[:width])
            all_pages.append("\n".join(lines))

        self.textarea_list.set_page_contents(all_pages)

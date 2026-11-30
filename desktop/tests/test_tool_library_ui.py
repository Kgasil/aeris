import tkinter as tk
import unittest
from unittest.mock import Mock

from aeris.catalog_index import CatalogIndex
from aeris.experience import CATEGORIES, GOALS, NAMES
from aeris.experience_help import HELP
from aeris.registry import load_catalog
from aeris.theme import configure
from aeris.tool_library_ui import ToolLibrary


class ToolLibraryTests(unittest.TestCase):
    def setUp(self):
        self.root=tk.Tk()
        self.addCleanup(self.root.destroy)
        self.root.geometry('1100x640')
        self.modules=load_catalog()
        self.opened=[]
        self.favorites=[]
        self.recent=[]
        configure(self.root,'Escuro')

        def open_tool(name):
            self.opened.append(name)
            self.recent[:]=[name,*[n for n in self.recent if n!=name]]

        def toggle(name):
            if name in self.favorites:
                self.favorites.remove(name)
            else:
                self.favorites.append(name)

        self.library=ToolLibrary(self.root,index=CatalogIndex(self.modules,NAMES,CATEGORIES,HELP,GOALS),
                                 labels=NAMES,categories=CATEGORIES,theme='Escuro',open_tool=open_tool,
                                 favorites=lambda:self.favorites,toggle_favorite=toggle,recents=lambda:self.recent)
        self.library.pack(fill='both',expand=True)
        self.root.update()

    def test_full_catalog_routes_stable_names_to_hub_callback(self):
        library=self.library
        self.assertEqual([m.id for m in library.visible],list(range(1,51)))
        self.assertEqual(len(library.categories),11)
        for module in self.modules:
            library.open_buttons[module.name].invoke()
        self.assertEqual(self.opened,[m.name for m in self.modules])

    def test_accent_insensitive_search_and_category_intersect(self):
        library=self.library
        library.query.set('REUNIOES')
        self.assertIn('Meeting',[m.name for m in library.visible])
        library.category.set(CATEGORIES['Files']); library.refresh()
        self.assertNotIn('Meeting',[m.name for m in library.visible])
        library.query.set('')
        self.assertEqual(len(library.visible),5)
        self.assertTrue(all(m.category=='Files' for m in library.visible))
        library.query.set('zzzzz sem registro')
        self.assertEqual(library.visible,())
        self.assertEqual(library.result.get(),'0 de 50')

    def test_favorites_recent_order_and_failed_preference(self):
        library=self.library
        library.favorite_buttons['Meeting'].invoke()
        library.scope.set('Favoritas'); library.refresh()
        self.assertEqual([m.name for m in library.visible],['Meeting'])
        library.toggle_favorite=Mock()
        library.favorite_buttons['Meeting'].invoke()
        library.toggle_favorite.assert_called_once_with('Meeting')
        self.assertIn('salvar',library.status.get())
        self.recent[:]=['Meeting','Voice','Meeting','invalid-id']
        library.scope.set('Recentes'); library.refresh()
        self.assertEqual([m.name for m in library.visible],['Meeting','Voice'])
        self.recent.clear(); library.refresh()
        self.assertEqual(library.visible,())

    def test_cards_reflow_and_keyboard_target_can_be_revealed(self):
        library=self.library
        for width,columns in ((1000,3),(700,2),(445,1)):
            with self.subTest(width=width):
                self.root.geometry(f'{width}x600'); self.root.update()
                self.assertEqual(library.columns,columns)
                self.assertLessEqual(library.cards['Spotlight'].winfo_width(),library.canvas.winfo_width())
        library.reveal(library.cards['Metadata'])
        self.root.update_idletasks()
        self.assertGreater(library.canvas.yview()[0],0)

    def test_shared_search_does_not_call_destroyed_widgets(self):
        query=self.library.query
        self.library.destroy()
        query.set('inutilizado')


if __name__=='__main__':
    unittest.main()

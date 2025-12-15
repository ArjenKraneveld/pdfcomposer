from pathlib import Path

import yaml
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
import os
from pypdf import PdfReader, PdfWriter
from toga import App, Box, Button, Label, ErrorDialog, OpenFileDialog, Table, Window, Divider

CONF_FILE_PATH = "pdfcomposer.yml"


class Composer(Box):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_home = Path.home()
        self.conf = self.load_conf()
        self.selected_file: Path | None = None

        # Main window
        self.main_window = Window(title="PDF Composer", size=(500, 600))

        # Button to select the input PDF
        self.select_file_button = Button(
            "Select PDF",
            on_press=self.select_pdf,
            style=Pack(margin=5)
        )

        # Label for selected file
        self.selected_file_label = Label(
            "No file selected",
            style=Pack(margin=5)
        )

        # Selection widget for pages
        self.page_selection = Table(
            headings=["Page"],
            id="page_selection",
            style=Pack(flex=1, margin=5, visibility="hidden"),
            data=[],
            multiple_select=True
        )

        # Button to recompose the PDF
        self.recompose_button = Button(
            "Recompose PDF",
            on_press=self.recompose_pdf,
            style=Pack(margin=5)
        )

        # Status label
        self.status_label = Label(
            "",
            style=Pack(margin=5)
        )

        # Main box layout
        self.style.update(direction=COLUMN, margin=10)
        self.add(Box(
                    children=[
                        Label("Select a PDF file:"),
                        Box(
                            children=[
                                self.select_file_button,
                                self.selected_file_label
                            ],
                            style=Pack(direction=ROW, margin=5, align_items="center")
                        )

                    ],
                    style=Pack(direction=COLUMN, margin=5)
                ))
        self.add(Box(
                    children=[
                        self.recompose_button,
                    ],
                    style=Pack(direction=ROW, margin=5)
                ))
        self.add(Box(
                    children=[
                        self.status_label,
                    ],
                    style=Pack(direction=ROW, margin=5)
                ))
        self.add(Box(
                    children=[
                        Divider(),
                        Label("Select pages to keep:"),
                        self.page_selection,
                    ],
                    style=Pack(direction=COLUMN, margin=5, flex=1)
                ))

    async def select_pdf(self, widget):

        # File picker for selecting the input PDF
        initial_directory = self.conf["last_dir"] if "last_dir" in self.conf else Path.home()
        file_dialog = OpenFileDialog(
            title="Select File to Recompose",
            initial_directory=initial_directory,
            file_types=["PDF"]
        )
        dialog_result = await self.main_window.dialog(file_dialog)
        if dialog_result:
            # Check file
            if not os.path.isfile(dialog_result):
                await self.main_window.dialog(ErrorDialog(
                    title="File error",
                    message="The selected item is not a file."
                ))
                return
            if os.path.splitext(os.path.basename(dialog_result))[1] != ".pdf":
                await self.main_window.dialog(ErrorDialog(
                    title="File error",
                    message="The selected file does not have a pdf extension."
                ))
                return
            self.save_app_conf("last_dir", os.path.dirname(dialog_result))

            self.selected_file = dialog_result

            # Handle the selection of an input PDF file.
            self.selected_file_label.text = f"Selected: {os.path.basename(self.selected_file)}"
            self.load_pages(self.selected_file)

    def load_pages(self, file_path):
        """Load the pages of the selected PDF into the selection widget."""
        try:
            with open(file_path, "rb") as file:
                reader = PdfReader(file)
                num_pages = len(reader.pages)
                self.page_selection.data = [{"page": f"Page {i+1}", "index": i} for i in range(num_pages)]
                self.status_label.text = f"Loaded {num_pages} pages."
            self.page_selection.style.visibility = "visible"
        except Exception as e:
            self.status_label.text = f"Error: {e}"

    def recompose_pdf(self, widget):
        """Recompose the PDF with the selected pages and save it."""
        input_path = self.selected_file
        if not input_path:
            self.status_label.text = "Please select input and output files."
            return
        output_name = os.path.splitext(os.path.basename(self.selected_file))[0] + "_recomposed.pdf"
        output_path = os.path.join(os.path.dirname(self.selected_file), output_name)

        try:
            with open(input_path, "rb") as file:
                reader = PdfReader(file)
                writer = PdfWriter()
                selected_indices = [int(row.index) for row in self.page_selection.selection]
                for index in selected_indices:
                    writer.add_page(reader.pages[index])
                with open(output_path, "wb") as output_file:
                    writer.write(output_file)
                self.status_label.text = f"PDF saved to {output_name}"
        except Exception as e:
            self.status_label.text = f"Error: {e}"

    def load_conf(self):
        conf_file_path = os.path.join(self.user_home, CONF_FILE_PATH)
        if os.path.isfile(conf_file_path):
            with open(conf_file_path, 'r') as conf_file:
                return yaml.safe_load(conf_file)
        else:

            return dict()

    def save_app_conf(self, key, value):
        self.conf[key] = value
        with open(os.path.join(self.user_home, CONF_FILE_PATH), "w") as conf_file:
            yaml.dump(self.conf, conf_file)

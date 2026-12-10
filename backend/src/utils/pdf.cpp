#include "utils/pdf.hpp"

#include <cstddef>
#include <fstream>
#include <iterator>
#include <memory>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include <fmt/format.h>

#include <OutputStringBufferStream.h>
#include <PDFPage.h>
#include <PDFRectangle.h>
#include <PDFTextString.h>
#include <PDFUsedFont.h>
#include <PDFWriter.h>
#include <PageContentContext.h>

namespace foodgram::utils {
namespace {

constexpr double kPageWidth = 595.2756;  // A4, points
constexpr double kPageHeight = 841.8898;
constexpr double kFontSize = 14.0;
constexpr double kLineHeight = 20.0;
constexpr double kTitleX = 50.0;
constexpr double kItemX = 70.0;
constexpr double kTopMargin = 50.0;
constexpr double kBottomMargin = 50.0;

void CheckPdf(PDFHummus::EStatusCode status, std::string_view message) {
    if (status != PDFHummus::eSuccess) {
        throw std::runtime_error(std::string{message});
    }
}

class PdfDocument final {
public:
    PdfDocument() {
        CheckPdf(
            writer_.StartPDFForStream(&output_, ePDFVersion16),
            "Failed to create PDF document"
        );

        auto& info = writer_.GetDocumentContext().GetTrailerInformation().GetInfo();
        info.Title = PDFTextString{}.FromUTF8("Список покупок");
        info.Creator = PDFTextString{}.FromUTF8("Foodgram");
        info.Producer = PDFTextString{}.FromUTF8("Foodgram");
    }

    PdfDocument(const PdfDocument&) = delete;
    PdfDocument& operator=(const PdfDocument&) = delete;

    // The font bytes are cached by the caller. PDF-Writer parses them once per
    // document and embeds a subset into the result.
    PDFUsedFont* LoadFont(const PdfFont& font) {
        const std::vector<IOBasicTypes::Byte> data(font.data.begin(), font.data.end());
        auto* used_font = writer_.GetFontForFile(data);
        if (!used_font) {
            throw std::runtime_error("Failed to load PDF font: " + font.path);
        }
        return used_font;
    }

    void AddLine(PDFUsedFont& font, const std::string& text, double x) {
        if (page_ && y_ < kBottomMargin) {
            FinishPage();
        }
        if (!page_) {
            StartPage(font);
        }

        CheckPdf(context_->Tm(1.0, 0.0, 0.0, 1.0, x, y_), "Failed to position PDF text");
        CheckPdf(context_->Tj(text), "Failed to write PDF text");
        y_ -= kLineHeight;
    }

    std::string Finish() {
        FinishPage();
        CheckPdf(writer_.EndPDFForStream(), "Failed to save PDF document");
        return output_.ToString();
    }

private:
    void StartPage(PDFUsedFont& font) {
        page_ = std::make_unique<PDFPage>();
        page_->SetMediaBox(PDFRectangle(0.0, 0.0, kPageWidth, kPageHeight));

        context_ = writer_.StartPageContentContext(page_.get());
        if (!context_) {
            throw std::runtime_error("Failed to start PDF page");
        }

        CheckPdf(context_->BT(), "Failed to start PDF text");
        context_->Tf(&font, kFontSize);
        y_ = kPageHeight - kTopMargin;
    }

    void FinishPage() {
        if (!page_) {
            return;
        }

        CheckPdf(context_->ET(), "Failed to finish PDF text");
        CheckPdf(writer_.EndPageContentContext(context_), "Failed to finish PDF page");

        auto* page = page_.release();
        CheckPdf(writer_.WritePageAndRelease(page), "Failed to write PDF page");
        context_ = nullptr;
    }

    OutputStringBufferStream output_;
    PDFWriter writer_;

    std::unique_ptr<PDFPage> page_;
    PageContentContext* context_{};
    double y_{};
};

}  // namespace

PdfFont LoadPdfFont(std::string path) {
    std::ifstream file{path, std::ios::binary};
    if (!file) {
        throw std::runtime_error("Failed to open PDF font: " + path);
    }

    std::string data{
        std::istreambuf_iterator<char>{file},
        std::istreambuf_iterator<char>{}
    };
    if (data.empty()) {
        throw std::runtime_error("PDF font is empty: " + path);
    }

    return PdfFont{std::move(path), std::move(data)};
}

std::string RenderShoppingListPdf(
    const std::vector<ShoppingListIngredient>& ingredients,
    const PdfFont& font
) {
    PdfDocument pdf;
    auto* used_font = pdf.LoadFont(font);

    pdf.AddLine(*used_font, "Список ингредиентов:", kTitleX);

    std::size_t index = 1;
    for (const auto& ingredient : ingredients) {
        const auto line = fmt::format(
            "{}. {} ({}) - {}",
            index++,
            ingredient.name,
            ingredient.measurement_unit,
            ingredient.amount
        );
        pdf.AddLine(*used_font, line, kItemX);
    }

    return pdf.Finish();
}

}  // namespace foodgram::utils

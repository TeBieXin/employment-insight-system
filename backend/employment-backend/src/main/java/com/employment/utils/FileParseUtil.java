package com.employment.utils;

import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;
import org.apache.poi.xwpf.usermodel.XWPFDocument;
import org.apache.poi.xwpf.usermodel.XWPFParagraph;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;

public class FileParseUtil {

    /**
     * 解析上传的文件，提取文本内容
     */
    public static String parseFile(MultipartFile file) throws IOException {
        String filename = file.getOriginalFilename();
        if (filename == null) {
            throw new IllegalArgumentException("文件名为空");
        }

        String extension = filename.substring(filename.lastIndexOf(".")).toLowerCase();

        switch (extension) {
            case ".pdf":
                return parsePDF(file.getInputStream());
            case ".docx":
            case ".doc":
                return parseWord(file.getInputStream());
            case ".txt":
                return parseText(file.getInputStream());
            default:
                throw new IllegalArgumentException("不支持的文件格式: " + extension);
        }
    }

    /**
     * 解析 PDF 文件
     */
    private static String parsePDF(InputStream inputStream) throws IOException {
        try (PDDocument document = PDDocument.load(inputStream)) {
            PDFTextStripper stripper = new PDFTextStripper();
            return stripper.getText(document);
        }
    }

    /**
     * 解析 Word 文件
     */
    private static String parseWord(InputStream inputStream) throws IOException {
        try (XWPFDocument document = new XWPFDocument(inputStream)) {
            StringBuilder text = new StringBuilder();
            List<XWPFParagraph> paragraphs = document.getParagraphs();

            for (XWPFParagraph paragraph : paragraphs) {
                text.append(paragraph.getText()).append("\n");
            }

            return text.toString();
        }
    }

    /**
     * 解析文本文件
     */
    private static String parseText(InputStream inputStream) throws IOException {
        return new String(inputStream.readAllBytes(), "UTF-8");
    }

    /**
     * 验证文件大小
     */
    public static boolean validateFileSize(MultipartFile file, long maxSize) {
        return file.getSize() <= maxSize;
    }

    /**
     * 验证文件类型
     */
    public static boolean validateFileType(MultipartFile file) {
        String filename = file.getOriginalFilename();
        if (filename == null) {
            return false;
        }

        String extension = filename.substring(filename.lastIndexOf(".")).toLowerCase();
        return extension.equals(".pdf") ||
                extension.equals(".docx") ||
                extension.equals(".doc") ||
                extension.equals(".txt");
    }
}
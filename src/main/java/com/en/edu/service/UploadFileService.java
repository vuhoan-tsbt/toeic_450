package com.en.edu.service;

import com.cloudinary.Cloudinary;
import com.en.edu.model.ListFileRequest;
import com.en.edu.utils.Constants;
import lombok.RequiredArgsConstructor;
import lombok.SneakyThrows;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.util.*;

@Service
@RequiredArgsConstructor
public class UploadFileService {

    private final Cloudinary cloudinary;

    @SneakyThrows
    @Transactional(rollbackFor = Exception.class)
    public List<String> uploadFile(ListFileRequest listFileRequests) {

        List<String> resultPaths = new ArrayList<>();

        if (listFileRequests.getFiles() == null) {
            return resultPaths;
        }
        for (MultipartFile file : listFileRequests.getFiles()) {
            // Làm sạch tên file
            String safeFileName = getSafeFileName(file.getOriginalFilename());

            // Tạo file tạm với tên đã xử lý
            File tempFile = File.createTempFile("temp_", safeFileName);
            file.transferTo(tempFile);

            // Upload với folder và đặt public_id = folder/safeFileName (không có đuôi file)
            String folder = listFileRequests.getFolder();
            Map<String, Object> params = new HashMap<>();
            params.put("folder", folder);
            params.put("public_id", safeFileName.replaceAll("\\.[^.]+$", ""));

            // upload file
            Map uploadResult = cloudinary.uploader().upload(tempFile, params);
            // Lấy đường dẫn secure_url từ kết quả trả về
            String secureUrl = (String) uploadResult.get("secure_url");

            String version = uploadResult.get("version").toString();

            // Lưu lại folder + tên file
            String fileName = file.getOriginalFilename();
            resultPaths.add( "v" + version + Constants.SLASH + folder + Constants.SLASH + fileName);
//            resultPaths.add(secureUrl);

            // Xóa file tạm sau khi dùng
            tempFile.delete();
        }

        return resultPaths;
    }


    public static String getSafeFileName(String originalFileName) {
        if (originalFileName == null || originalFileName.isBlank()) {
            return "file_" + System.currentTimeMillis() + ".jpg";
        }

        String extension = "";
        String baseName = "";

        int lastDot = originalFileName.lastIndexOf(".");
        if (lastDot >= 0) {
            baseName = originalFileName.substring(0, lastDot);
            extension = originalFileName.substring(lastDot + 1);
        } else {
            baseName = originalFileName;
            extension = "jpg"; // fallback nếu không có đuôi
        }

        // Làm sạch tên file: chỉ giữ chữ, số, gạch dưới và gạch ngang
        baseName = baseName.replaceAll("[^a-zA-Z0-9-_]", "_");

        // Nếu tên rỗng sau khi làm sạch
        if (baseName.isBlank()) {
            baseName = "file_" + System.currentTimeMillis();
        }

        return baseName + "." + extension;
    }
}

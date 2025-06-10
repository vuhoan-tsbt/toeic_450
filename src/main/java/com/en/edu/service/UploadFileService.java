package com.en.edu.service;

import com.cloudinary.Cloudinary;
import com.en.edu.model.ListFileRequest;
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
            // Tạo file tạm từ MultipartFile
            File tempFile = File.createTempFile("temp_", file.getOriginalFilename());
            file.transferTo(tempFile);

            // Upload với folder được chỉ định
            Map<String, Object> params = new HashMap<>();
            params.put("folder", listFileRequests.getFolder());

            // upload file
            Map uploadResult = cloudinary.uploader().upload(tempFile, params);
            // Lấy đường dẫn secure_url từ kết quả trả về
            String secureUrl = (String) uploadResult.get("secure_url");

            // Lưu lại folder + tên file
            String folder = listFileRequests.getFolder();
            String fileName = file.getOriginalFilename();
            resultPaths.add(folder + "/" + fileName);
            resultPaths.add(secureUrl);

            // Xóa file tạm sau khi dùng
            tempFile.delete();
        }

        return resultPaths;
    }
}

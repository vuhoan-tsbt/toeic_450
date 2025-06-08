package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.service.UploadFileService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@RestController
@RequestMapping("api/v1/upload-file")
@RequiredArgsConstructor
public class UploadFileController {

    private final UploadFileService uploadFileService;
    @PostMapping("/upload")
    public APIResponse<String> uploadImage(@RequestBody MultipartFile file) throws IOException {
          String url = uploadFileService.uploadFile(file);
          return APIResponse.okStatus(url);
    }
}

package com.en.edu.controller;

import com.en.edu.model.APIResponse;
import com.en.edu.model.ListFileRequest;
import com.en.edu.service.UploadFileService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;



@RestController
@RequestMapping("api/v1/upload-file")
@RequiredArgsConstructor
public class UploadFileController {

    private final UploadFileService uploadFileService;
    @PostMapping("/upload")
    public APIResponse<?> uploadImage(@ModelAttribute ListFileRequest fileRequest) {
          return APIResponse.okStatus(uploadFileService.uploadFile(fileRequest));
    }
}

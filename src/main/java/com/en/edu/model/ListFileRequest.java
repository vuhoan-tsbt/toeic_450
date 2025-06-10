package com.en.edu.model;

import lombok.Data;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@Data
public class ListFileRequest {
    List<MultipartFile> files;
    String folder;
}

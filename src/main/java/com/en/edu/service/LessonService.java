package com.en.edu.service;

import com.en.edu.entity.LessonEntity;
import com.en.edu.entity.SectionEntity;
import com.en.edu.exception.MessageCode;
import com.en.edu.exception.ServiceApiException;
import com.en.edu.model.request.LessonAdminRequest;
import com.en.edu.model.request.LessonRequest;
import com.en.edu.model.response.ListIdResponse;
import com.en.edu.repository.LessonRepository;
import com.en.edu.repository.SectionRepository;
import com.en.edu.utils.Constants;
import lombok.RequiredArgsConstructor;
import lombok.SneakyThrows;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class LessonService extends BaseService {

    private final LessonRepository lessonRepository;
    private final SectionRepository sectionRepository;

    @SneakyThrows
    @Transactional(rollbackFor = Exception.class)
    public ListIdResponse createLesson(LessonAdminRequest request) {
        SectionEntity section = sectionRepository.findById(request.getSectionId()).orElseThrow(() ->
                new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
        List<LessonEntity> lessonEntities = new ArrayList<>();
        for (LessonRequest lessonRequest : request.getLessonRequestList()) {
            LessonEntity lessonEntity = new LessonEntity();
            lessonEntity.setSection(section);
            lessonEntity.setOrderNumber(lessonRequest.getOrderNumber());
            lessonEntity.setContentType(lessonRequest.getContentType());
            if (lessonRequest.getFile() != null) {
                lessonEntity.setVideoUrl(Constants.COURSE_FOLDER + lessonRequest.getFile());
            }
            lessonEntities.add(lessonEntity);
        }
        lessonRepository.saveAll(lessonEntities);
        ListIdResponse idsResponse = new ListIdResponse();
        idsResponse.setIdsInsert(lessonEntities.stream().map(LessonEntity::getId).collect(Collectors.toList()));
        return idsResponse;
    }
}

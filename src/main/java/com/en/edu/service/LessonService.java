package com.en.edu.service;

import com.en.edu.entity.LessonEntity;
import com.en.edu.entity.SectionEntity;
import com.en.edu.exception.MessageCode;
import com.en.edu.exception.ServiceApiException;
import com.en.edu.model.PageInfo;
import com.en.edu.model.dto.LessonAdminDto;
import com.en.edu.model.request.LessonAdminRequest;
import com.en.edu.model.request.LessonRequest;
import com.en.edu.model.request.UpdateLessonRequest;
import com.en.edu.model.response.IdResponse;
import com.en.edu.model.response.ListIdResponse;
import com.en.edu.repository.LessonRepository;
import com.en.edu.repository.SectionRepository;
import com.en.edu.utils.PageUtils;
import com.en.edu.utils.StringRanDom;
import lombok.RequiredArgsConstructor;
import lombok.SneakyThrows;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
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
                lessonEntity.setVideoUrl(lessonRequest.getFile());
            }
            lessonEntities.add(lessonEntity);
        }
        lessonRepository.saveAll(lessonEntities);
        ListIdResponse idsResponse = new ListIdResponse();
        idsResponse.setIdsInsert(lessonEntities.stream().map(LessonEntity::getId).collect(Collectors.toList()));
        return idsResponse;
    }

    public PageInfo<LessonAdminDto> getListLesson(Integer page, Integer limit, String title) {
        Pageable pageable = this.buildPageRequest(page, limit);
        Page<LessonAdminDto> adminDtos = lessonRepository.getListLesson(pageable, StringRanDom.isNullOrEmpty(title) ? null : title.trim());
        adminDtos.forEach(p -> p.setVideoUrl(this.getImageUrl(p.getVideoUrl())));
        return PageUtils.pagingResponse(adminDtos);
    }

    @SneakyThrows
    @Transactional(rollbackFor = Exception.class)
    public IdResponse updateLesson(Integer id, UpdateLessonRequest lessonRequest) {
        LessonEntity lessonEntity = lessonRepository.findById(id).orElseThrow(() ->
                new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
        lessonEntity.setTitle(lessonRequest.getTitle());
        lessonEntity.setTextContent(lessonRequest.getTextContent());
        lessonRepository.save(lessonEntity);
        return new IdResponse(lessonEntity.getId());
    }
}

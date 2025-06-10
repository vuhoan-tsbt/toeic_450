package com.en.edu.service;

import com.en.edu.entity.CourseEntity;
import com.en.edu.entity.SectionEntity;
import com.en.edu.exception.MessageCode;
import com.en.edu.exception.ServiceApiException;
import com.en.edu.model.PageInfo;
import com.en.edu.model.dto.SectionListDto;
import com.en.edu.model.request.CreateAndUpdateSectionRequest;
import com.en.edu.model.request.EditSectionRequest;
import com.en.edu.model.response.IdResponse;
import com.en.edu.model.response.ListIdResponse;
import com.en.edu.repository.CourseRepository;
import com.en.edu.repository.SectionRepository;
import com.en.edu.utils.PageUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class SectionService extends BaseService{

    private final SectionRepository sectionRepository;
    private final CourseRepository courseRepository;


    public PageInfo<SectionListDto> getListService(String sectionName, Integer page, Integer limit) {
        Pageable pageable = this.buildPageRequest(page, limit);
        Page<SectionListDto> listDtoPageable = sectionRepository.getListSections(pageable, sectionName);
        return PageUtils.pagingResponse(listDtoPageable);
    }

    @Transactional(rollbackFor = Exception.class)
    public ListIdResponse editSectionEndpoint(CreateAndUpdateSectionRequest editSectionRequests) {
        CourseEntity course = courseRepository.getByIdCourse(editSectionRequests.getCourseId()).orElseThrow(() ->
                new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
        ListIdResponse listIdResponse = new ListIdResponse();
        List<SectionEntity> sectionEntitiesInsert = new ArrayList<>();
        List<SectionEntity> sectionEntitiesUpdate = new ArrayList<>();
        for (EditSectionRequest editSectionRequest : editSectionRequests.getEditSectionRequests()) {
            SectionEntity sectionEntity;
            if (editSectionRequest.getId() == null) {

                sectionEntity = new SectionEntity();
                sectionEntity.setSectionName(editSectionRequest.getSectionName());
                sectionEntity.setOrderNumber(editSectionRequest.getOrderNumber());
                sectionEntity.setCourseInfo(course);
                sectionEntitiesInsert.add(sectionEntity);

            } else {
                sectionEntity = sectionRepository.findById(editSectionRequest.getId()).orElseThrow(() ->
                        new ServiceApiException(MessageCode.ERRORS_COMMON_001.getCode(), MessageCode.ERRORS_COMMON_001.getDisplay()));
                sectionEntity.setSectionName(editSectionRequest.getSectionName());
                sectionEntity.setOrderNumber(editSectionRequest.getOrderNumber());
                sectionEntitiesUpdate.add(sectionEntity);
            }
        }
        if (!sectionEntitiesInsert.isEmpty()) {
            sectionRepository.saveAll(sectionEntitiesInsert);
        }
        if (!sectionEntitiesUpdate.isEmpty()) {
            sectionRepository.saveAll(sectionEntitiesUpdate);
        }
        listIdResponse.setIdsInsert(sectionEntitiesInsert.stream().map(SectionEntity::getId).collect(Collectors.toList()));
        listIdResponse.setIdsUpdate(sectionEntitiesUpdate.stream().map(SectionEntity::getId).collect(Collectors.toList()));
        return listIdResponse;
    }
}

package com.en.edu.service;

import com.en.edu.model.PageInfo;
import com.en.edu.model.dto.SectionListDto;
import com.en.edu.repository.SectionRepository;
import com.en.edu.utils.PageUtils;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class SectionService extends BaseService{

    private final SectionRepository sectionRepository;


    public PageInfo<SectionListDto> getListService(String sectionName, Integer page, Integer limit) {
        Pageable pageable = this.buildPageRequest(page, limit);
        Page<SectionListDto> listDtoPageable = sectionRepository.getListSections(pageable, sectionName);
        return PageUtils.pagingResponse(listDtoPageable);
    }
}
